"""Mada Video Downloader - interface graphique moderne (CustomTkinter)."""
import io
import json
import os
import queue
import subprocess
import sys
import threading
import urllib.request
from tkinter import filedialog, messagebox

import customtkinter as ctk
from yt_dlp.utils import DownloadCancelled

import updater
from core import AUDIO_FORMATS, QUALITIES, VIDEO_FORMATS, DownloadOptions, download, get_info
from i18n import LANGUAGES, Translator, system_language

try:
    from PIL import Image
except ImportError:  # miniatures désactivées
    Image = None

APP_NAME = "Mada Video Downloader"


def _patch_ctk_buttons():
    """CustomTkinter 6: tsy mandeha ny clic raha tsy nahita <Enter> aloha ny bokotra
    (curseur mitsambikina, RustDesk / bureau à distance, tap amin'ny touchpad...).
    Eto: ampy ho clic izay rehetra mivoaka ao anatin'ny bokotra."""
    cls = ctk.CTkButton
    if getattr(cls, "_mada_patched", False):
        return
    orig_release = getattr(cls, "_on_release", None)
    orig_clicked = getattr(cls, "_clicked", None)

    def _pointer_inside(self):
        try:
            x, y = self.winfo_pointerxy()
            w = self.winfo_containing(x, y)
            return w is not None and str(w).startswith(str(self))
        except Exception:
            return True

    if orig_release is not None:
        def _on_release(self, event=None):
            if _pointer_inside(self):
                self._mouse_inside = True
            return orig_release(self, event)

        cls._on_release = _on_release
    elif orig_clicked is not None:  # CustomTkinter 5.x: efa mandeha amin'ny <Button-1>
        pass
    cls._mada_patched = True


_patch_ctk_buttons()
CONFIG = os.path.join(os.path.expanduser("~"), ".mada_video_downloader.json")

ACCENT = ("#E53935", "#EF5350")
ACCENT_HOVER = ("#C62828", "#E53935")
BG = ("#F4F5F7", "#121317")
CARD = ("#FFFFFF", "#1C1E24")
BORDER = ("#E3E5E8", "#2A2D35")
MUTED = ("#6B7280", "#9CA3AF")
FIELD = ("#F7F8FA", "#24262E")
SECONDARY = ("#ECEEF1", "#2A2D35")
SECONDARY_HOVER = ("#DDE0E4", "#353944")
TEXT = ("#111827", "#F3F4F6")


def load_config() -> dict:
    try:
        with open(CONFIG, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_config(cfg: dict):
    try:
        with open(CONFIG, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


class App(ctk.CTk):
    def __init__(self):
        self.cfg = load_config()
        ctk.set_appearance_mode(self.cfg.get("theme", "system"))
        ctk.set_default_color_theme("blue")
        super().__init__(fg_color=BG)
        self.t = Translator(self.cfg.get("lang") or system_language())
        self.title(f"{APP_NAME}  v{updater.VERSION}")
        self.geometry("900x820")
        self.minsize(780, 700)

        self.q = queue.Queue()
        self.worker = None
        self.cancel_flag = threading.Event()
        self.analyze_token = 0
        self.thumb_img = None
        self.info_text = ""

        # état conservé quand on change de langue
        self.v_url = ctk.StringVar()
        self.v_mode = "video"
        self.v_quality = ctk.StringVar(value=self.cfg.get("quality", "Best"))
        self.v_format = ctk.StringVar(value=self.cfg.get("format", "mp4"))
        self.v_items = ctk.StringVar()
        self.v_single = ctk.BooleanVar(value=False)
        self.v_subs = ctk.BooleanVar(value=False)
        self.v_dir = ctk.StringVar(value=self.cfg.get("dir") or DownloadOptions(url="").output_dir)
        self.status_key = "ready"
        self.progress_value = 0.0
        self.log_lines = []

        self.root = None
        self._build()
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.after(100, self._poll)
        threading.Thread(target=self._check_update, daemon=True).start()

    # ------------------------------------------------------------------ UI
    def _font(self, size=13, weight="normal"):
        return ctk.CTkFont(size=size, weight=weight)

    def _card(self, parent):
        return ctk.CTkFrame(parent, fg_color=CARD, corner_radius=16, border_width=1, border_color=BORDER)

    def _label(self, parent, text, size=13, weight="normal", color=TEXT):
        return ctk.CTkLabel(parent, text=text, font=self._font(size, weight), text_color=color, anchor="w")

    def _secondary_btn(self, parent, text, cmd, width=110):
        return ctk.CTkButton(parent, text=text, command=cmd, width=width, height=40, corner_radius=10,
                             fg_color=SECONDARY, hover_color=SECONDARY_HOVER, text_color=TEXT,
                             font=self._font(13, "bold"))

    def _build(self):
        t = self.t
        if self.root is not None:
            self.root.destroy()
        self.root = ctk.CTkFrame(self, fg_color="transparent")
        self.root.pack(fill="both", expand=True, padx=24, pady=20)
        r = self.root

        # ---- en-tête
        head = ctk.CTkFrame(r, fg_color="transparent")
        head.pack(fill="x", pady=(0, 16))
        logo = ctk.CTkLabel(head, text="⬇", width=48, height=48, corner_radius=14, fg_color=ACCENT,
                            text_color="#FFFFFF", font=self._font(24, "bold"))
        logo.pack(side="left")
        titles = ctk.CTkFrame(head, fg_color="transparent")
        titles.pack(side="left", padx=12)
        self._label(titles, APP_NAME, 20, "bold").pack(anchor="w")
        self._label(titles, t("subtitle"), 12, color=MUTED).pack(anchor="w")

        right = ctk.CTkFrame(head, fg_color="transparent")
        right.pack(side="right")
        names = list(LANGUAGES.values())
        self.lang_menu = ctk.CTkOptionMenu(right, values=names, width=130, height=34, corner_radius=10,
                                           fg_color=SECONDARY, button_color=SECONDARY, button_hover_color=SECONDARY_HOVER,
                                           text_color=TEXT, dropdown_font=self._font(13), font=self._font(13),
                                           command=self._change_lang)
        self.lang_menu.set(LANGUAGES[t.lang])
        self.lang_menu.pack(side="right", padx=(8, 0))
        self.theme_keys = ["light", "dark", "system"]
        self.theme_seg = ctk.CTkSegmentedButton(
            right, values=[t(k) for k in self.theme_keys], height=34, corner_radius=10,
            selected_color=CARD, selected_hover_color=CARD, fg_color=SECONDARY, unselected_color=SECONDARY,
            unselected_hover_color=SECONDARY_HOVER, text_color=TEXT, font=self._font(12, "bold"),
            command=self._change_theme)
        self.theme_seg.set(t(self.cfg.get("theme", "system")))
        self.theme_seg.pack(side="right")

        # ---- carte lien
        c1 = self._card(r)
        c1.pack(fill="x", pady=(0, 12))
        row = ctk.CTkFrame(c1, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=(16, 12))
        self.url_entry = ctk.CTkEntry(row, textvariable=self.v_url, placeholder_text=t("url_placeholder"),
                                      height=44, corner_radius=10, border_width=1, border_color=BORDER,
                                      fg_color=FIELD, font=self._font(14))
        self.url_entry.pack(side="left", fill="x", expand=True)
        self.url_entry.bind("<Return>", lambda e: self._inspect())
        self._secondary_btn(row, t("paste"), self._paste).pack(side="left", padx=(8, 0))
        ctk.CTkButton(row, text=t("analyze"), command=self._inspect, width=120, height=44,
                      corner_radius=10, fg_color=TEXT, hover_color=MUTED, text_color=BG,
                      font=self._font(13, "bold")).pack(side="left", padx=(8, 0))

        self.info_row = ctk.CTkFrame(c1, fg_color="transparent")
        self.info_row.pack(fill="x", padx=16, pady=(0, 16))
        self.thumb = ctk.CTkLabel(self.info_row, text="▶", text_color=MUTED, font=self._font(22), width=128, height=72, corner_radius=8, fg_color=FIELD)
        self.thumb.pack(side="left")
        info_txt = ctk.CTkFrame(self.info_row, fg_color="transparent")
        info_txt.pack(side="left", fill="x", expand=True, padx=12)
        self.info_title = self._label(info_txt, self.info_text or "—", 14, "bold")
        self.info_title.pack(anchor="w", fill="x")
        self.info_meta = self._label(info_txt, "", 12, color=MUTED)
        self.info_meta.pack(anchor="w")
        if self.thumb_img:
            self.thumb.configure(image=self.thumb_img, text="")

        # ---- carte options
        c2 = self._card(r)
        c2.pack(fill="x", pady=(0, 12))
        c2.grid_columnconfigure((0, 1, 2), weight=1, uniform="o")
        self.mode_keys = ["video", "audio"]
        self.mode_seg = ctk.CTkSegmentedButton(
            c2, values=[t("video"), t("audio")], height=38, corner_radius=10,
            selected_color=CARD, selected_hover_color=CARD, fg_color=SECONDARY, unselected_color=SECONDARY,
            unselected_hover_color=SECONDARY_HOVER, text_color=TEXT, font=self._font(13, "bold"),
            command=self._mode_changed)
        self.mode_seg.grid(row=0, column=0, columnspan=3, sticky="ew", padx=16, pady=(16, 12))

        def field(col, label, widget_factory):
            box = ctk.CTkFrame(c2, fg_color="transparent")
            box.grid(row=1, column=col, sticky="ew", padx=(16 if col == 0 else 8, 16 if col == 2 else 8))
            self._label(box, label, 12, "bold", MUTED).pack(anchor="w", pady=(0, 4))
            w = widget_factory(box)
            w.pack(fill="x")
            return w

        menu_kw = dict(height=38, corner_radius=10, fg_color=FIELD, button_color=FIELD,
                       button_hover_color=SECONDARY_HOVER, text_color=TEXT, font=self._font(13),
                       dropdown_font=self._font(13))
        self.quality_menu = field(0, t("quality"), lambda p: ctk.CTkOptionMenu(
            p, values=list(QUALITIES), variable=self.v_quality, **menu_kw))
        self.format_menu = field(1, t("format"), lambda p: ctk.CTkOptionMenu(
            p, values=VIDEO_FORMATS, variable=self.v_format, **menu_kw))
        field(2, t("items"), lambda p: ctk.CTkEntry(
            p, textvariable=self.v_items, placeholder_text=t("items_hint"), height=38, corner_radius=10,
            border_width=1, border_color=BORDER, fg_color=FIELD, font=self._font(13)))

        sw = ctk.CTkFrame(c2, fg_color="transparent")
        sw.grid(row=2, column=0, columnspan=3, sticky="ew", padx=16, pady=(14, 16))
        ctk.CTkSwitch(sw, text=t("single"), variable=self.v_single, progress_color=ACCENT,
                      font=self._font(13)).pack(side="left")
        ctk.CTkSwitch(sw, text=t("subtitles"), variable=self.v_subs, progress_color=ACCENT,
                      font=self._font(13)).pack(side="left", padx=(24, 0))

        # ---- carte dossier
        c3 = self._card(r)
        c3.pack(fill="x", pady=(0, 16))
        row3 = ctk.CTkFrame(c3, fg_color="transparent")
        row3.pack(fill="x", padx=16, pady=16)
        self._label(row3, t("folder"), 13, "bold").pack(side="left", padx=(0, 10))
        ctk.CTkEntry(row3, textvariable=self.v_dir, height=40, corner_radius=10, border_width=1,
                     border_color=BORDER, fg_color=FIELD, font=self._font(13)).pack(side="left", fill="x", expand=True)
        self._secondary_btn(row3, t("browse"), self._choose_dir).pack(side="left", padx=(8, 0))
        self._secondary_btn(row3, t("open"), self._open_dir, width=140).pack(side="left", padx=(8, 0))

        # ---- actions
        act = ctk.CTkFrame(r, fg_color="transparent")
        act.pack(fill="x")
        self.btn = ctk.CTkButton(act, text="⬇   " + t("download"), command=self._start, height=52,
                                 corner_radius=14, fg_color=ACCENT, hover_color=ACCENT_HOVER,
                                 font=self._font(16, "bold"))
        self.btn.pack(side="left", fill="x", expand=True)
        self.cancel_btn = ctk.CTkButton(act, text="✕  " + t("cancel"), command=self._cancel, width=140,
                                        height=52, corner_radius=14, fg_color="transparent", border_width=2,
                                        border_color=ACCENT, text_color=ACCENT, hover_color=SECONDARY,
                                        font=self._font(14, "bold"))
        self.cancel_btn.pack(side="left", padx=(10, 0))

        self.progress = ctk.CTkProgressBar(r, height=10, corner_radius=5, progress_color=ACCENT, fg_color=SECONDARY)
        self.progress.pack(fill="x", pady=(14, 6))
        self.progress.set(self.progress_value)
        self.status = self._label(r, t(self.status_key), 13, color=MUTED)
        self.status.pack(fill="x")

        self._label(r, t("activity"), 12, "bold", MUTED).pack(anchor="w", pady=(12, 4))
        self.log = ctk.CTkTextbox(r, height=120, corner_radius=12, border_width=1, border_color=BORDER,
                                  fg_color=CARD, font=ctk.CTkFont(family="Consolas", size=12))
        self.log.pack(fill="both", expand=True)
        for line in self.log_lines:
            self.log.insert("end", line + "\n")
        self.log.configure(state="disabled")

        self.mode_seg.set(self.mode_seg.cget("values")[self.mode_keys.index(self.v_mode)])
        self._apply_mode()
        self._set_busy(bool(self.worker and self.worker.is_alive()))

    # ------------------------------------------------------------------ préférences
    def _change_lang(self, name):
        code = next(k for k, v in LANGUAGES.items() if v == name)
        self.t = Translator(code)
        self.cfg["lang"] = code
        save_config(self.cfg)
        self._build()

    def _change_theme(self, label):
        key = self.theme_keys[[self.t(k) for k in self.theme_keys].index(label)]
        self.cfg["theme"] = key
        save_config(self.cfg)
        ctk.set_appearance_mode(key)

    def _mode_changed(self, label):
        self.v_mode = self.mode_keys[self.mode_seg.cget("values").index(label)]
        self.v_format.set("mp3" if self.v_mode == "audio" else "mp4")
        self._apply_mode()

    def _apply_mode(self):
        audio = self.v_mode == "audio"
        self.format_menu.configure(values=AUDIO_FORMATS if audio else VIDEO_FORMATS)
        self.quality_menu.configure(state="disabled" if audio else "normal")

    def _on_close(self):
        self.cfg.update(quality=self.v_quality.get(), dir=self.v_dir.get())
        if self.v_mode == "video":
            self.cfg["format"] = self.v_format.get()
        save_config(self.cfg)
        self.cancel_flag.set()
        self.destroy()

    # ------------------------------------------------------------------ petites actions
    def _paste(self):
        try:
            self.v_url.set(self.clipboard_get().strip())
        except Exception:
            pass

    def _choose_dir(self):
        d = filedialog.askdirectory(initialdir=self.v_dir.get())
        if d:
            self.v_dir.set(d)

    def _open_dir(self):
        d = self.v_dir.get()
        os.makedirs(d, exist_ok=True)
        if sys.platform.startswith("win"):
            os.startfile(d)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", d])
        else:
            subprocess.Popen(["xdg-open", d])

    def _write(self, text):
        self.log_lines.append(text)
        self.log_lines = self.log_lines[-500:]
        self.log.configure(state="normal")
        self.log.insert("end", text + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def _set_status(self, key=None, text=None):
        if key:
            self.status_key = key
        self.status.configure(text=text if text is not None else self.t(self.status_key))

    def _set_busy(self, busy):
        self.btn.configure(state="disabled" if busy else "normal")
        self.cancel_btn.configure(state="normal" if busy else "disabled")

    # ------------------------------------------------------------------ analyse
    def _inspect(self):
        url = self.v_url.get().strip()
        if not url:
            return
        self.analyze_token += 1
        token = self.analyze_token
        self._set_status("analyzing")
        self.cancel_btn.configure(state="normal")

        def put(*msg):
            if token == self.analyze_token:  # tsy asehoy raha efa nofoanana
                self.q.put(msg)

        def run():
            try:
                info = get_info(url)
                if info.get("_type") == "playlist":
                    entries = list(info.get("entries") or [])
                    meta = ("playlist", info.get("playlist_count") or "?")
                    thumbs = info.get("thumbnails") or (entries[0].get("thumbnails") if entries else None) or []
                else:
                    meta = ("video", info.get("duration_string") or "?")
                    thumbs = info.get("thumbnails") or []
                thumb_url = info.get("thumbnail") or (thumbs[-1].get("url") if thumbs else None)
                img = None
                if thumb_url and Image:
                    req = urllib.request.Request(thumb_url, headers={"User-Agent": "Mozilla/5.0"})
                    with urllib.request.urlopen(req, timeout=10) as r:
                        img = Image.open(io.BytesIO(r.read())).convert("RGB")
                put("info", info.get("title") or url, meta, img)
                put("status", "ready")
            except Exception as e:
                put("log", f"✗ {e}")
                put("status", "error")
            put("analyzed")

        threading.Thread(target=run, daemon=True).start()

    def _show_info(self, title, meta, img):
        self.info_text = title
        self.info_title.configure(text=title)
        kind, val = meta
        if kind == "playlist":
            text = self.t("playlist_info", n=val) if val != "?" else self.t("playlist_info", n=0).split(" · ")[0]
        else:
            text = self.t("video_info", d=val)
        self.info_meta.configure(text=text)
        if img is not None:
            img.thumbnail((256, 144))
            self.thumb_img = ctk.CTkImage(light_image=img, dark_image=img, size=(128, int(128 * img.height / img.width)))
            self.thumb.configure(image=self.thumb_img, text="")

    # ------------------------------------------------------------------ téléchargement
    def _start(self):
        url = self.v_url.get().strip()
        if not url:
            messagebox.showwarning(APP_NAME, self.t("enter_url"))
            return
        if self.worker and self.worker.is_alive():
            return
        audio = self.v_mode == "audio"
        opts = DownloadOptions(
            url=url,
            output_dir=self.v_dir.get(),
            quality=self.v_quality.get(),
            container="mp4" if audio else self.v_format.get(),
            audio_only=audio,
            audio_format=self.v_format.get() if audio else "mp3",
            playlist_items=self.v_items.get().strip(),
            no_playlist=self.v_single.get(),
            subtitles=self.v_subs.get(),
        )
        self.cancel_flag.clear()
        self._set_busy(True)
        self.progress_value = 0
        self.progress.set(0)
        self._write(f"→ {url}")

        def hook(d):
            if self.cancel_flag.is_set():
                raise DownloadCancelled()
            if d["status"] == "downloading":
                total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
                done = d.get("downloaded_bytes") or 0
                pct = done / total if total else 0
                name = os.path.basename(d.get("filename", ""))
                spd = (d.get("_speed_str") or "").strip()
                eta = (d.get("_eta_str") or "").strip()
                self.q.put(("progress", pct, f"{self.t('downloading')}  {pct * 100:5.1f}%  ·  {spd}  ·  {eta}  ·  {name[:60]}"))
            elif d["status"] == "finished":
                self.q.put(("log", "✓ " + os.path.basename(d.get("filename", ""))))

        def run():
            try:
                code = download(opts, hook, Logger(self.q))
                self.q.put(("done", "done" if code == 0 else "done_errors"))
            except DownloadCancelled:
                self.q.put(("done", "cancelled"))
            except Exception as e:
                if self.cancel_flag.is_set():
                    self.q.put(("done", "cancelled"))
                else:
                    self.q.put(("log", f"✗ {e}"))
                    self.q.put(("done", "error"))

        self.worker = threading.Thread(target=run, daemon=True)
        self.worker.start()

    def _cancel(self):
        if self.worker and self.worker.is_alive():
            self.cancel_flag.set()  # mijanona ny téléchargement
        else:
            self.analyze_token += 1  # foanana ny analyse
            self._set_status("cancelled")
            self._set_busy(False)

    # ------------------------------------------------------------------ mise à jour
    def _check_update(self):
        try:
            rel = updater.check()
            if rel:
                self.q.put(("update", rel))
        except Exception:
            pass

    def _offer_update(self, rel):
        if not messagebox.askyesno(APP_NAME, self.t("update_available", tag=rel.get("tag_name", ""))):
            return
        self._set_status("updating")

        def run():
            try:
                if updater.install(rel, lambda p: self.q.put(("progress", p / 100, f"{self.t('updating')} {p:4.0f}%"))):
                    self.q.put(("quit",))
            except Exception as e:
                self.q.put(("log", f"✗ {e}"))

        threading.Thread(target=run, daemon=True).start()

    # ------------------------------------------------------------------ boucle UI
    def _poll(self):
        try:
            while True:
                msg = self.q.get_nowait()
                kind = msg[0]
                if kind == "log":
                    self._write(msg[1])
                elif kind == "status":
                    self._set_status(msg[1])
                elif kind == "info":
                    self._show_info(*msg[1:])
                elif kind == "analyzed":
                    self._set_busy(bool(self.worker and self.worker.is_alive()))
                elif kind == "progress":
                    self.progress_value = msg[1]
                    self.progress.set(msg[1])
                    self._set_status(text=msg[2])
                elif kind == "update":
                    self._offer_update(msg[1])
                elif kind == "quit":
                    self.destroy()
                    return
                elif kind == "done":
                    self._set_busy(False)
                    if msg[1] == "done":
                        self.progress_value = 1
                        self.progress.set(1)
                    self._set_status(msg[1])
        except queue.Empty:
            pass
        self.after(100, self._poll)


class Logger:
    def __init__(self, q):
        self.q = q

    def debug(self, msg):
        if not msg.startswith("[debug]") and not msg.startswith("[download]"):
            self.q.put(("log", msg))

    def info(self, msg):
        self.q.put(("log", msg))

    def warning(self, msg):
        self.q.put(("log", "⚠ " + msg))

    def error(self, msg):
        self.q.put(("log", "✗ " + msg))


if __name__ == "__main__":
    App().mainloop()
