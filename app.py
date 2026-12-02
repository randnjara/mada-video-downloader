"""Mada Video Downloader - interface graphique (Tkinter)."""
import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import updater
from core import AUDIO_FORMATS, QUALITIES, VIDEO_FORMATS, DownloadOptions, download, get_info

APP_NAME = "Mada Video Downloader"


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


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME}  v{updater.VERSION}")
        self.geometry("760x560")
        self.minsize(640, 480)
        self.q = queue.Queue()
        self.worker = None
        self._build()
        self.after(100, self._poll)
        threading.Thread(target=self._check_update, daemon=True).start()

    # ---------- fanavaozana ho azy ----------
    def _check_update(self):
        try:
            rel = updater.check()
            if rel:
                self.q.put(("update", rel))
        except Exception:
            pass  # tsy misy internet: tsy maninona

    def _offer_update(self, rel):
        tag = rel.get("tag_name", "")
        if not messagebox.askyesno(APP_NAME, f"Misy version vaovao {tag}.\nHavaozina izao ve?"):
            return
        self.status.set("Maka ny version vaovao…")

        def run():
            try:
                quit_now = updater.install(rel, lambda p: self.q.put(("progress", p, f"Fanavaozana {p:4.0f}%")))
                if quit_now:
                    self.q.put(("quit",))
            except Exception as e:
                self.q.put(("log", f"✗ Fanavaozana: {e}"))

        threading.Thread(target=run, daemon=True).start()

    # ---------- UI ----------
    def _build(self):
        pad = {"padx": 8, "pady": 4}
        top = ttk.Frame(self)
        top.pack(fill="x", **pad)
        ttk.Label(top, text="Rohy (video na playlist):").pack(anchor="w")
        row = ttk.Frame(top)
        row.pack(fill="x")
        self.url = tk.StringVar()
        ttk.Entry(row, textvariable=self.url).pack(side="left", fill="x", expand=True)
        ttk.Button(row, text="Apetaho", command=self._paste).pack(side="left", padx=4)
        ttk.Button(row, text="Jereo", command=self._inspect).pack(side="left")

        opt = ttk.LabelFrame(self, text="Safidy")
        opt.pack(fill="x", **pad)

        self.mode = tk.StringVar(value="video")
        ttk.Radiobutton(opt, text="Video", variable=self.mode, value="video", command=self._mode_changed).grid(row=0, column=0, sticky="w", **pad)
        ttk.Radiobutton(opt, text="Audio fotsiny", variable=self.mode, value="audio", command=self._mode_changed).grid(row=0, column=1, sticky="w", **pad)

        ttk.Label(opt, text="Kalitao:").grid(row=1, column=0, sticky="w", **pad)
        self.quality = tk.StringVar(value="Best")
        self.quality_cb = ttk.Combobox(opt, textvariable=self.quality, values=list(QUALITIES), state="readonly", width=14)
        self.quality_cb.grid(row=1, column=1, sticky="w", **pad)

        ttk.Label(opt, text="Format:").grid(row=1, column=2, sticky="w", **pad)
        self.container = tk.StringVar(value="mp4")
        self.container_cb = ttk.Combobox(opt, textvariable=self.container, values=VIDEO_FORMATS, state="readonly", width=8)
        self.container_cb.grid(row=1, column=3, sticky="w", **pad)

        ttk.Label(opt, text="Playlist (oh: 1-10,15):").grid(row=2, column=0, sticky="w", **pad)
        self.items = tk.StringVar()
        ttk.Entry(opt, textvariable=self.items, width=16).grid(row=2, column=1, sticky="w", **pad)

        self.no_playlist = tk.BooleanVar()
        ttk.Checkbutton(opt, text="Video tokana ihany", variable=self.no_playlist).grid(row=2, column=2, columnspan=2, sticky="w", **pad)

        self.subs = tk.BooleanVar()
        ttk.Checkbutton(opt, text="Sous-titres", variable=self.subs).grid(row=3, column=0, sticky="w", **pad)
        self.sub_langs = tk.StringVar(value="fr,en,mg")
        ttk.Entry(opt, textvariable=self.sub_langs, width=16).grid(row=3, column=1, sticky="w", **pad)

        out = ttk.Frame(self)
        out.pack(fill="x", **pad)
        ttk.Label(out, text="Dossier:").pack(side="left")
        self.outdir = tk.StringVar(value=DownloadOptions(url="").output_dir)
        ttk.Entry(out, textvariable=self.outdir).pack(side="left", fill="x", expand=True, padx=4)
        ttk.Button(out, text="…", width=3, command=self._choose_dir).pack(side="left")
        ttk.Button(out, text="Sokafy", command=self._open_dir).pack(side="left", padx=4)

        act = ttk.Frame(self)
        act.pack(fill="x", **pad)
        self.btn = ttk.Button(act, text="⬇  Télécharger", command=self._start)
        self.btn.pack(side="left")
        self.status = tk.StringVar(value="Vonona")
        ttk.Label(act, textvariable=self.status).pack(side="left", padx=10)

        self.progress = ttk.Progressbar(self, maximum=100)
        self.progress.pack(fill="x", **pad)

        self.log = tk.Text(self, height=12, state="disabled", wrap="word")
        self.log.pack(fill="both", expand=True, **pad)

    def _mode_changed(self):
        audio = self.mode.get() == "audio"
        self.quality_cb.configure(state="disabled" if audio else "readonly")
        self.container_cb.configure(values=AUDIO_FORMATS if audio else VIDEO_FORMATS)
        self.container.set("mp3" if audio else "mp4")

    def _paste(self):
        try:
            self.url.set(self.clipboard_get().strip())
        except tk.TclError:
            pass

    def _choose_dir(self):
        d = filedialog.askdirectory(initialdir=self.outdir.get())
        if d:
            self.outdir.set(d)

    def _open_dir(self):
        d = self.outdir.get()
        os.makedirs(d, exist_ok=True)
        if sys.platform.startswith("win"):
            os.startfile(d)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", d])
        else:
            subprocess.Popen(["xdg-open", d])

    def _write(self, text):
        self.log.configure(state="normal")
        self.log.insert("end", text + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    # ---------- actions ----------
    def _inspect(self):
        url = self.url.get().strip()
        if not url:
            return
        self.status.set("Mijery…")

        def run():
            try:
                info = get_info(url)
                if info.get("_type") == "playlist":
                    n = len(list(info.get("entries") or []))
                    self.q.put(("log", f"Playlist: {info.get('title')} — video {n}"))
                else:
                    self.q.put(("log", f"Video: {info.get('title')} ({info.get('duration_string', '?')})"))
                self.q.put(("status", "Vonona"))
            except Exception as e:
                self.q.put(("log", f"✗ {e}"))
                self.q.put(("status", "Nisy olana"))

        threading.Thread(target=run, daemon=True).start()

    def _start(self):
        url = self.url.get().strip()
        if not url:
            messagebox.showwarning(APP_NAME, "Ampidiro aloha ny rohy.")
            return
        if self.worker and self.worker.is_alive():
            return
        audio = self.mode.get() == "audio"
        opts = DownloadOptions(
            url=url,
            output_dir=self.outdir.get(),
            quality=self.quality.get(),
            container="mp4" if audio else self.container.get(),
            audio_only=audio,
            audio_format=self.container.get() if audio else "mp3",
            playlist_items=self.items.get().strip(),
            no_playlist=self.no_playlist.get(),
            subtitles=self.subs.get(),
            sub_langs=self.sub_langs.get(),
        )
        self.btn.configure(state="disabled")
        self.progress["value"] = 0
        self._write(f"→ {url}")

        def hook(d):
            if d["status"] == "downloading":
                total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
                done = d.get("downloaded_bytes") or 0
                pct = done * 100 / total if total else 0
                name = os.path.basename(d.get("filename", ""))
                self.q.put(("progress", pct, f"{pct:5.1f}%  {d.get('_speed_str', '').strip()}  {name[:50]}"))
            elif d["status"] == "finished":
                self.q.put(("log", "✓ " + os.path.basename(d.get("filename", ""))))

        def run():
            try:
                code = download(opts, hook, Logger(self.q))
                self.q.put(("done", code))
            except Exception as e:
                self.q.put(("log", f"✗ {e}"))
                self.q.put(("done", 1))

        self.worker = threading.Thread(target=run, daemon=True)
        self.worker.start()

    def _poll(self):
        try:
            while True:
                msg = self.q.get_nowait()
                kind = msg[0]
                if kind == "log":
                    self._write(msg[1])
                elif kind == "status":
                    self.status.set(msg[1])
                elif kind == "progress":
                    self.progress["value"] = msg[1]
                    self.status.set(msg[2])
                elif kind == "update":
                    self._offer_update(msg[1])
                elif kind == "quit":
                    self.destroy()
                    return
                elif kind == "done":
                    self.btn.configure(state="normal")
                    self.progress["value"] = 100 if msg[1] == 0 else self.progress["value"]
                    self.status.set("Vita ✓" if msg[1] == 0 else "Vita, saingy nisy video tsy tafidina")
        except queue.Empty:
            pass
        self.after(100, self._poll)


if __name__ == "__main__":
    App().mainloop()
