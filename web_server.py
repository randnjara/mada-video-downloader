"""Mada Video Downloader - interface web locale (comme MeTube, sans Docker).

Lance un petit serveur sur http://127.0.0.1:47815 et l'interface s'ouvre dans le navigateur.
"""
from __future__ import annotations

import hmac
import json
import os
import re
import secrets
import subprocess
import sys
import threading
import time
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, urlparse
import urllib.request

from yt_dlp.utils import DownloadCancelled

from core import AUDIO_FORMATS, QUALITIES, VIDEO_FORMATS, DownloadOptions, download, flat_map, get_entries, get_info
from i18n import LANGUAGES, T, system_language

try:
    from version import VERSION
except ImportError:
    VERSION = "dev"

HOST = "127.0.0.1"
HERE = os.path.dirname(os.path.abspath(__file__))
BASE_PORT = int(os.environ.get("MADA_PORT", "47815"))  # port tsy dia ampiasain'ny app hafa
PORT_FILE = os.path.join(HERE, ".port")
PORT = BASE_PORT
WEB = os.path.join(HERE, "web")
IDLE_EXIT = 15 * 60  # mijanona ho azy raha tsy misy mampiasa 15 minitra
MAX_PARALLEL = 2

MIME = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
        ".css": "text/css; charset=utf-8", ".json": "application/json", ".png": "image/png",
        ".svg": "image/svg+xml", ".ico": "image/x-icon", ".webmanifest": "application/manifest+json"}

last_seen = time.time()
jobs: dict[str, dict] = {}
jobs_lock = threading.Lock()
slots = threading.Semaphore(MAX_PARALLEL)


def default_dir() -> str:
    return DownloadOptions(url="").output_dir


REMOTE_KEEP_HOURS = 24  # video alain'ny olona avy amin'ny internet : fafana ho azy aorian'ny 24 ora


def remote_dir(user: str) -> str:
    safe = re.sub(r"[^A-Za-z0-9._-]", "_", user or "_")
    return os.path.join(default_dir(), "_internet", safe)


def cleanup_remote_files():
    """Mamafa ireo fichier tao amin'ny _internet efa mihoatra ny REMOTE_KEEP_HOURS."""
    while True:
        base = os.path.join(default_dir(), "_internet")
        limit = time.time() - REMOTE_KEEP_HOURS * 3600
        with jobs_lock:
            busy = {os.path.normcase(f) for j in jobs.values() if j["status"] in ("queued", "downloading", "paused") for f in j["files"]}
        for root, dirs, files in os.walk(base, topdown=False):
            for f in files:
                fp = os.path.join(root, f)
                try:
                    if os.path.getmtime(fp) < limit and os.path.normcase(fp) not in busy:
                        os.remove(fp)
                except OSError:
                    pass
            if root != base:
                try:
                    os.rmdir(root)  # raha foana ihany
                except OSError:
                    pass
        time.sleep(1800)


# ---------------------------------------------------------------- accès depuis Internet (Tailscale Funnel)
REMOTE_FILE = os.path.join(HERE, "remote.json")
remote_lock = threading.RLock()  # reentrant: load_remote() azo antsoina ao anaty "with remote_lock"
login_fails = {"n": 0, "until": 0.0}


def load_remote() -> dict:
    """{url, users{}, sessions[]} — comptes pour l'accès depuis Internet, gardés sur le PC."""
    with remote_lock:
        r = {}
        for path in (REMOTE_FILE, REMOTE_FILE + ".bak"):  # .bak: raha simba ny fichier (jiro tapaka)
            try:
                with open(path, encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    r = data
                    break
            except Exception:  # noqa: BLE001
                continue
        r.setdefault("url", "")
        r.setdefault("users", {})
        # sessions taloha (code d'accès) tsy manan-kery intsony
        r["sessions"] = [x for x in r.get("sessions", []) if isinstance(x, dict) and x.get("u") in r["users"]]
        r.pop("code", None)
        return r


def save_remote(r: dict):
    # fsync: tena voasoratra eo amin'ny disque vao soloina (tsy ho simba raha tapaka ny jiro)
    for path in (REMOTE_FILE, REMOTE_FILE + ".bak"):
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(r, f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)


USER_RE = re.compile(r"^[A-Za-z0-9._-]{3,32}$")
PBKDF2_ITER = 200_000


def _hash(password: str, salt: bytes, it: int = PBKDF2_ITER) -> str:
    import hashlib
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, it).hex()


def add_user(username: str, password: str) -> str | None:
    """Mamerina hadisoana (code) na None raha vita."""
    if not USER_RE.match(username or ""):
        return "bad_username"
    if len(password or "") < 6:
        return "bad_password"
    r = load_remote()
    salt = secrets.token_bytes(16)
    with remote_lock:
        r["users"][username.lower()] = {"name": username, "salt": salt.hex(), "hash": _hash(password, salt),
                                        "iter": PBKDF2_ITER, "created": int(time.time()), "max_devices": DEFAULT_DEVICES}
        save_remote(r)
    return None


def delete_user(username: str):
    r = load_remote()
    key = (username or "").lower()
    with remote_lock:
        r["users"].pop(key, None)
        r["sessions"] = [x for x in r["sessions"] if x.get("u") != key]
        save_remote(r)


DEFAULT_DEVICES = 2


def describe_ua(ua: str) -> str:
    """Anarana fohy ho an'ny fitaovana (oh: « Chrome · Android »)."""
    ua = ua or ""
    os_ = next((n for k, n in (("Android", "Android"), ("iPhone", "iPhone"), ("iPad", "iPad"), ("Windows", "Windows"),
                               ("Mac OS", "Mac"), ("CrOS", "Chromebook"), ("Linux", "Linux")) if k in ua), "?")
    br = next((n for k, n in (("Edg/", "Edge"), ("OPR/", "Opera"), ("SamsungBrowser", "Samsung Internet"),
                              ("Firefox/", "Firefox"), ("Chrome/", "Chrome"), ("Safari/", "Safari")) if k in ua), "Navigateur")
    return f"{br} · {os_}"


def session_id(token: str) -> str:
    import hashlib
    return hashlib.sha256(token.encode()).hexdigest()[:10]  # aseho fa tsy ny token mihitsy


def users_public(r: dict) -> list[dict]:
    out = []
    for key, u in r["users"].items():
        devs = [{"id": session_id(x["t"]), "name": x.get("dev") or "?", "ip": x.get("ip", ""), "last": x.get("last", 0),
                 "created": x.get("created", 0)} for x in r["sessions"] if x.get("u") == key]
        out.append({"name": u["name"], "max_devices": u.get("max_devices", DEFAULT_DEVICES),
                    "devices": sorted(devs, key=lambda d: -(d["last"] or 0))})
    return out


def set_max_devices(username: str, n: int):
    r = load_remote()
    with remote_lock:
        u = r["users"].get((username or "").lower())
        if u:
            u["max_devices"] = max(1, min(20, int(n)))
            save_remote(r)


def revoke_device(username: str, dev_id: str | None):
    """Manala fitaovana iray (na rehetra raha dev_id = None)."""
    r = load_remote()
    key = (username or "").lower()
    with remote_lock:
        r["sessions"] = [x for x in r["sessions"]
                         if not (x.get("u") == key and (dev_id is None or session_id(x["t"]) == dev_id))]
        save_remote(r)


def check_login(username: str, password: str, ua: str = "", ip: str = "", old_token: str = "") -> str | None:
    """Mamerina token session raha marina; misy fiarovana amin'ny fanandramana be loatra.
    Mamerina "LIMIT" raha efa feno ny fitaovana avela ho an'io compte io."""
    now = time.time()
    if now < login_fails["until"]:
        return None
    r = load_remote()
    key = (username or "").strip().lower()
    u = r["users"].get(key)
    # kajy foana na tsy misy aza ilay compte (mba tsy ho fantatra amin'ny fotoana)
    salt = bytes.fromhex(u["salt"]) if u else b"\0" * 16
    got = _hash(password or "", salt, u["iter"] if u else PBKDF2_ITER)
    if not u or not hmac.compare_digest(got, u["hash"]):
        login_fails["n"] += 1
        if login_fails["n"] >= 5:
            login_fails["until"] = now + min(3600, 30 * 2 ** (login_fails["n"] - 5))
        time.sleep(1)
        return None
    login_fails.update(n=0, until=0.0)
    with remote_lock:
        # fitaovana efa niditra teo aloha (cookie mbola manan-kery) : tsy maka toerana vaovao
        if old_token:
            r["sessions"] = [x for x in r["sessions"] if not hmac.compare_digest(x["t"], old_token)]
        mine = [x for x in r["sessions"] if x.get("u") == key]
        if len(mine) >= u.get("max_devices", DEFAULT_DEVICES):
            save_remote(r)
            return "LIMIT"
        token = secrets.token_urlsafe(32)
        now_i = int(time.time())
        r["sessions"] = (r["sessions"] + [{"t": token, "u": key, "dev": describe_ua(ua), "ip": ip,
                                           "created": now_i, "last": now_i}])[-500:]
        save_remote(r)
    return token


# ---------------------------------------------------------------- téléchargements
class JobLogger:
    def __init__(self, job):
        self.job = job

    def _add(self, msg):
        with jobs_lock:
            self.job["log"].append(msg)
            del self.job["log"][:-40]

    def debug(self, msg):
        if not msg.startswith("[debug]") and not msg.startswith("[download] "):
            self._add(msg)

    def info(self, msg):
        self._add(msg)

    def warning(self, msg):
        self._add("⚠ " + msg)

    def error(self, msg):
        self._add("✗ " + msg)
        with jobs_lock:
            self.job["error"] = msg
            m = ERR_RE.search(msg)
            if m:
                extractor, vid, reason = m.group(1), m.group(2), m.group(3).strip()
                if vid not in self.job["done_ids"]:
                    seen = self.job["seen"].get(vid, {})
                    self.job["failed"][vid] = {"id": vid, "extractor": extractor, "reason": reason,
                                               "kind": classify_error(reason), "index": seen.get("index"),
                                               "title": seen.get("title"), "url": seen.get("url")}


# "ERROR: [youtube] T4HbYf_oY4s: Private video. ..."
ERR_RE = re.compile(r"\[([\w:]+)\]\s+([A-Za-z0-9_-]{5,})\s*:\s*(.+)")


def classify_error(reason: str) -> str:
    r = reason.lower()
    if "private video" in r:
        return "private"
    if "not a bot" in r or "confirm you" in r or "page needs to be reloaded" in r:
        return "bot"
    if "sign in to confirm your age" in r or "age-restricted" in r or "inappropriate" in r:
        return "age"
    if "copyright" in r:
        return "copyright"
    if "not available in your country" in r or "geo" in r and "restrict" in r:
        return "geo"
    if "members-only" in r or "join this channel" in r:
        return "members"
    if "premiere" in r or "live event will begin" in r or "is upcoming" in r:
        return "upcoming"
    if "unavailable" in r or "removed" in r or "terminated" in r or "does not exist" in r:
        return "unavailable"
    if "timed out" in r or "connection" in r or "network" in r or "http error 5" in r:
        return "network"
    return "other"


def compress(nums) -> str:
    a = sorted(set(int(n) for n in nums))
    out, i = [], 0
    while i < len(a):
        j = i
        while j + 1 < len(a) and a[j + 1] == a[j] + 1:
            j += 1
        out.append(str(a[i]) if i == j else f"{a[i]}-{a[j]}")
        i = j + 1
    return ",".join(out)


def video_url(item: dict) -> str | None:
    if item.get("url"):
        return item["url"]
    if (item.get("extractor") or "").lower().startswith("youtube"):
        return f"https://www.youtube.com/watch?v={item['id']}"
    return None


def resolve_failed(job: dict, opts: DownloadOptions):
    """Mameno ny laharana sy lohatenin'ireo video tsy tafidina (video privée tsy mahazo lohateny)."""
    missing = [f for f in job["failed"].values() if f.get("index") is None or not f.get("title")]
    if not missing:
        return
    try:
        mapping = flat_map(opts.url, opts.playlist_items)
    except Exception:  # noqa: BLE001
        return
    with jobs_lock:
        for f in job["failed"].values():
            m = mapping.get(f["id"])
            if m:
                f["index"] = f.get("index") or m.get("index")
                f["title"] = f.get("title") or m.get("title")
                f["url"] = f.get("url") or m.get("url")


def _add_final_file(job: dict, path: str):
    with jobs_lock:
        if path and path not in job["files"]:
            job["files"].append(path)


def run_job(job: dict, opts: DownloadOptions):
    job["_opts"] = opts
    gen = job.setdefault("gen", 0)
    opts.extra = dict(opts.extra or {}, post_hooks=[lambda path: _add_final_file(job, path)])
    job["status"] = "queued"
    with slots:
        if job.get("gen") != gen:
            return  # efa notohizana tamin'ny thread vaovao raha mbola niandry teto
        if job["cancel"]:
            job["status"] = "paused" if job.get("pause") else "cancelled"
            return
        job["status"] = "downloading"

        def hook(d):
            if job["cancel"]:
                raise DownloadCancelled()
            if d["status"] == "downloading":
                total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
                done = d.get("downloaded_bytes") or 0
                info = d.get("info_dict") or {}
                with jobs_lock:
                    if info.get("id") and info["id"] not in job["seen"]:
                        job["seen"][info["id"]] = {"index": info.get("playlist_index"), "title": info.get("title"),
                                                   "url": info.get("webpage_url")}
                    job["progress"] = round(done * 100 / total, 1) if total else job["progress"]
                    job["speed"] = (d.get("_speed_str") or "").strip()
                    job["eta"] = (d.get("_eta_str") or "").strip()
                    job["file"] = os.path.basename(d.get("filename", ""))
                    pos = info.get("playlist_autonumber") or info.get("playlist_index")
                    if pos:
                        job["item"] = f'{pos}/{info.get("n_entries") or "?"}'
                    if info.get("title") and not job.get("title_fixed"):
                        job["title"] = info["title"]
            elif d["status"] == "finished":
                info = d.get("info_dict") or {}
                with jobs_lock:
                    job["done_files"] += 1
                    if info.get("id"):
                        job["done_ids"].add(info["id"])
                        job["failed"].pop(info["id"], None)  # nety tamin'ny fanandramana faharoa
                    job["progress"] = 100

        try:
            code = download(opts, hook, JobLogger(job))
            if job["failed"]:
                resolve_failed(job, opts)
            if code == 0 and not job["failed"]:
                job["status"] = "done"
            else:
                job["status"] = "partial" if job["done_ids"] else "error"
        except DownloadCancelled:
            job["status"] = "paused" if job.get("pause") else "cancelled"
        except Exception as e:  # noqa: BLE001
            job["status"] = ("paused" if job.get("pause") else "cancelled") if job["cancel"] else "error"
            job["error"] = job.get("error") or str(e)
        finally:
            job["finished_at"] = time.time()


def start_job(p: dict, owner: str | None = None) -> dict:
    audio = p.get("mode") == "audio"
    fmt = p.get("format") or ("mp3" if audio else "mp4")
    opts = DownloadOptions(
        url=p["url"].strip(),
        output_dir=p.get("dir") or default_dir(),
        quality=p.get("quality") or "Best",
        container="mp4" if audio else (fmt if fmt in VIDEO_FORMATS else "mp4"),
        audio_only=audio,
        audio_format=fmt if fmt in AUDIO_FORMATS else "mp3",
        playlist_items=(p.get("items") or "").strip(),
        no_playlist=bool(p.get("single")),
        subtitles=bool(p.get("subs")),
    )
    job = {"id": uuid.uuid4().hex[:10], "url": opts.url, "title": p.get("title") or opts.url,
           "title_fixed": bool(p.get("title")), "thumb": p.get("thumb"), "mode": "audio" if audio else "video",
           "quality": opts.quality, "format": fmt, "dir": opts.output_dir, "status": "queued", "progress": 0,
           "speed": "", "eta": "", "file": "", "item": "", "done_files": 0, "error": "", "log": [],
           "cancel": False, "created": time.time(), "params": dict(p), "seen": {}, "done_ids": set(), "failed": {},
           "files": [], "owner": owner,
           "retry_of": p.get("retry_of")}
    with jobs_lock:
        jobs[job["id"]] = job
    threading.Thread(target=run_job, args=(job, opts), daemon=True).start()
    return job


def retry_job(job: dict, only: str | None = None) -> list[dict]:
    """Mamerina ireo video tsy tafidina (na iray ihany)."""
    failed = [f for f in job["failed"].values() if not only or f["id"] == only]
    if not failed:
        return []
    base = dict(job["params"])
    base["retry_of"] = job["id"]
    with_index = [f for f in failed if f.get("index")]
    created = []
    if with_index and not base.get("single"):
        p = dict(base, items=compress(f["index"] for f in with_index))
        p["title"] = (with_index[0].get("title") if len(with_index) == 1 else job["title"]) or job["title"]
        created.append(start_job(p, job.get("owner")))
    for f in failed:
        if f in with_index and not base.get("single"):
            continue
        url = video_url(f) or (job["url"] if base.get("single") or len(failed) == 1 else None)
        if url:
            created.append(start_job(dict(base, url=url, items="", single=True, title=f.get("title") or ""), job.get("owner")))
    # tsy aseho intsony ho "tsy tafidina" ireo naverina
    with jobs_lock:
        for f in failed:
            f["retried"] = True
    return created


def pause_job(job: dict) -> bool:
    """Atsahatra vetivety: ajanona ny yt-dlp fa tazonina ny .part sy ny fichier vita."""
    if job["status"] not in ("queued", "downloading"):
        return False
    job["pause"] = True
    job["cancel"] = True
    if job["status"] == "queued":
        job["status"] = "paused"  # mbola tsy nanomboka: tsy mila miandry
    return True


def resume_job(job: dict) -> bool:
    """Tohizana: averina alefa ilay job; tsy alaina indray ny efa vita, tohizana ny .part."""
    if job["status"] != "paused" or not job.get("_opts"):
        return False
    job.update(pause=False, cancel=False, status="queued", speed="", eta="", error="", gen=job.get("gen", 0) + 1)
    threading.Thread(target=run_job, args=(job, job["_opts"]), daemon=True).start()
    return True


def public(job: dict) -> dict:
    out = {k: v for k, v in job.items() if k not in ("cancel", "params", "seen", "done_ids", "failed", "files", "_opts", "pause", "gen")}
    out["files"] = [{"i": i, "name": os.path.basename(f), "size": os.path.getsize(f)}
                    for i, f in enumerate(job["files"]) if os.path.isfile(f)]
    out["done_count"] = len(job["done_ids"])
    out["failed"] = sorted(job["failed"].values(), key=lambda f: (f.get("index") is None, f.get("index") or 0))
    return out


# ---------------------------------------------------------------- dossier
def open_folder(path: str):
    os.makedirs(path, exist_ok=True)
    if sys.platform.startswith("win"):
        os.startfile(path)  # noqa: S606
    elif sys.platform == "darwin":
        subprocess.Popen(["open", path])
    else:
        subprocess.Popen(["xdg-open", path])


def choose_folder(initial: str) -> str:
    """Boîte de dialogue native, dans un processus séparé (pas de Tk dans le serveur)."""
    code = ("import tkinter as tk, tkinter.filedialog as f, sys;r=tk.Tk();r.withdraw();"
            "r.attributes('-topmost',True);p=f.askdirectory(initialdir=sys.argv[1]);print(p or '')")
    exe = sys.executable
    if exe.lower().endswith("pythonw.exe"):
        alt = os.path.join(os.path.dirname(exe), "python.exe")
        exe = alt if os.path.exists(alt) else exe
    out = subprocess.run([exe, "-c", code, initial], capture_output=True, text=True, timeout=600,
                         creationflags=0x08000000 if sys.platform.startswith("win") else 0)
    return out.stdout.strip()


# ---------------------------------------------------------------- HTTP
class Handler(BaseHTTPRequestHandler):
    server_version = "MadaVideo"

    def log_message(self, fmt, *args):  # silencieux
        pass

    def _host(self) -> str:
        return (self.headers.get("Host") or "").split(":")[0].lower()

    def _is_local(self) -> bool:
        """Eto amin'ny PC ihany (tsy avy amin'ny proxy Tailscale)."""
        forwarded = any(self.headers.get(h) for h in ("X-Forwarded-For", "X-Forwarded-Host", "Forwarded",
                                                      "Tailscale-Funnel-Request", "Tailscale-User-Login"))
        return self._host() in ("127.0.0.1", "localhost") and not forwarded and self.client_address[0] == "127.0.0.1"

    def _host_ok(self) -> bool:
        # anti DNS-rebinding : PC (localhost) na rohy Tailscale (*.ts.net) ihany
        if self._is_local() or self._host().endswith((".ts.net", ".trycloudflare.com")):
            return True
        named = (load_remote().get("named_tunnel") or {}).get("url", "")
        return bool(named) and self._host() == (urlparse(named).hostname or "").lower()

    def _token(self) -> str:
        for part in (self.headers.get("Cookie") or "").split(";"):
            k, _, v = part.strip().partition("=")
            if k == "mada_s":
                return v
        return ""

    def _session_user(self) -> str | None:
        """Anaran'ny compte (kely) ho an'ny fangatahana avy amin'ny internet; None raha tsy tafiditra."""
        token = self._token()
        if not token:
            return None
        r = load_remote()
        for x in r["sessions"]:
            if hmac.compare_digest(token, x["t"]):
                now_i = int(time.time())
                if now_i - x.get("last", 0) > 300:  # tsy soratana isaky ny fangatahana
                    with remote_lock:
                        x["last"] = now_i
                        save_remote(r)
                return x["u"]
        return None

    def _session_ok(self) -> bool:
        return self._is_local() or self._session_user() is not None

    def _owner(self) -> str | None:
        """None = PC (mahita ny rehetra); raha tsy izany anaran'ny compte."""
        return None if self._is_local() else self._session_user()

    def _send(self, code, body: bytes, ctype="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, obj, code=200):
        self._send(code, json.dumps(obj, ensure_ascii=False).encode())

    def _body(self) -> dict:
        n = int(self.headers.get("Content-Length") or 0)
        return json.loads(self.rfile.read(n) or b"{}")

    PUBLIC = {"/login.html", "/icon-192.png", "/icon-512.png", "/icon-maskable-512.png", "/manifest.webmanifest",
              "/sw.js", "/offline.html", "/api/ping"}

    def _log_remote(self, code_hint: str = ""):
        """Soratana ao amin'ny app.log ny fangatahana avy amin'ny internet (fanampiana raha misy olana)."""
        if not self._is_local():
            ip = self.headers.get("Cf-Connecting-Ip") or self.headers.get("X-Forwarded-For") or "?"
            print(f"[remote] {time.strftime('%H:%M:%S')} {self.command} {urlparse(self.path).path} host={self._host()} ip={ip} {code_hint}",
                  file=sys.stderr, flush=True)

    def do_GET(self):  # noqa: N802
        global last_seen
        if not self._host_ok():
            self._log_remote("REFUSED(host)")
            return self._send(403, b"forbidden", "text/plain")
        if urlparse(self.path).path in ("/", "/login.html", "/api/config"):
            self._log_remote("" if self._session_ok() else "(not logged in)")
        last_seen = time.time()
        u = urlparse(self.path)
        path = u.path
        if not self._session_ok() and path not in self.PUBLIC:
            if path.startswith("/api/"):
                return self._json({"error": "login"}, 401)
            self.send_response(302)
            self.send_header("Location", "/login.html")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if path == "/api/ping":
            body = json.dumps({"app": "mada", "version": VERSION}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            origin = self.headers.get("Origin") or ""
            if origin.endswith(".github.io"):  # pejy GitHub (rohy tsy miova) manamarina raha mandeha ny PC
                self.send_header("Access-Control-Allow-Origin", origin)
            self.end_headers()
            self.wfile.write(body)
            return
        if path == "/api/config":
            local = self._is_local()
            cfg = {"version": VERSION, "dir": default_dir(), "qualities": list(QUALITIES),
                   "video_formats": VIDEO_FORMATS, "audio_formats": AUDIO_FORMATS, "remote": not local,
                   "languages": LANGUAGES, "i18n": T, "system_lang": system_language()}
            if local:  # ny lisitry ny compte dia aseho eto amin'ny PC ihany
                r = load_remote()
                fixed = r.get("public_url") or r.get("url", "")
                cfg.update(remote_url=fixed, tunnel_url=r.get("url", ""), users=users_public(r))
            return self._json(cfg)
        if path == "/api/file":
            q = parse_qs(u.query)
            owner = self._owner()
            with jobs_lock:
                j = jobs.get((q.get("job") or [""])[0])
                if j and owner is not None and j.get("owner") != owner:
                    j = None  # tsy azo alaina ny fichier an'olon-kafa
                files = list(j["files"]) if j else []
            try:
                fpath = files[int((q.get("i") or ["-1"])[0])]
            except (ValueError, IndexError):
                return self._send(404, b"not found", "text/plain")
            if not os.path.isfile(fpath):
                return self._send(404, b"not found", "text/plain")
            name = os.path.basename(fpath)
            size = os.path.getsize(fpath)
            start, end = 0, size - 1
            rng = re.match(r"bytes=(\d*)-(\d*)$", self.headers.get("Range", "").strip())
            if rng and (rng.group(1) or rng.group(2)):
                if rng.group(1):
                    start = int(rng.group(1))
                    end = min(int(rng.group(2)), size - 1) if rng.group(2) else size - 1
                else:  # bytes=-N (farany)
                    start = max(0, size - int(rng.group(2)))
                if start > end or start >= size:
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{size}")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
                self.send_response(206)
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            else:
                self.send_response(200)
            mtime = os.path.getmtime(fpath)
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(end - start + 1))
            self.send_header("Last-Modified", self.date_time_string(mtime))
            self.send_header("ETag", f'"{int(mtime)}-{size}"')
            self.send_header("Content-Disposition", f"attachment; filename*=UTF-8''{quote(name)}")
            self.end_headers()
            left = end - start + 1
            with open(fpath, "rb") as f:
                f.seek(start)
                while left > 0 and (chunk := f.read(min(1024 * 256, left))):
                    self.wfile.write(chunk)
                    left -= len(chunk)
            return
        if path == "/api/jobs":
            owner = self._owner()
            with jobs_lock:
                mine = [j for j in jobs.values() if owner is None or j.get("owner") == owner]
                return self._json([public(j) for j in sorted(mine, key=lambda j: -j["created"])])
        # fichiers statiques
        rel = "index.html" if path in ("/", "") else path.lstrip("/")
        full = os.path.normpath(os.path.join(WEB, rel))
        if not full.startswith(WEB) or not os.path.isfile(full):
            return self._send(404, b"not found", "text/plain")
        with open(full, "rb") as f:
            data = f.read()
        self._send(200, data, MIME.get(os.path.splitext(full)[1], "application/octet-stream"))

    def do_POST(self):  # noqa: N802
        global last_seen
        if not self._host_ok() or "application/json" not in (self.headers.get("Content-Type") or ""):
            return self._send(403, b"forbidden", "text/plain")
        last_seen = time.time()
        path = urlparse(self.path).path
        try:
            p = self._body()
            if path == "/api/login":
                ip = self.headers.get("Cf-Connecting-Ip") or self.headers.get("X-Forwarded-For") or ""
                token = check_login(p.get("username", ""), p.get("password", ""),
                                    self.headers.get("User-Agent", ""), ip.split(",")[0].strip(), self._token())
                self._log_remote("login LIMIT" if token == "LIMIT" else ("login OK" if token else "login FAILED"))
                if token == "LIMIT":
                    return self._json({"error": "device_limit"}, 403)
                if not token:
                    return self._json({"error": "login", "no_users": not load_remote()["users"]}, 403)
                body = json.dumps({"ok": True}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Set-Cookie", f"mada_s={token}; Path=/; Max-Age=15552000; HttpOnly; Secure; SameSite=Strict")
                self.end_headers()
                self.wfile.write(body)
                return
            if not self._session_ok():
                return self._json({"error": "login"}, 401)
            if path.startswith("/api/users/"):
                if not self._is_local():  # ny PC ihany no mitantana ny compte
                    return self._json({"error": "local only"}, 403)
                name = p.get("username") or ""
                if path == "/api/users/add":
                    err = add_user(name.strip(), p.get("password") or "")
                    if err:
                        return self._json({"error": err}, 400)
                elif path == "/api/users/delete":
                    delete_user(name)
                elif path == "/api/users/limit":
                    set_max_devices(name, p.get("max_devices") or DEFAULT_DEVICES)
                elif path == "/api/users/revoke":
                    revoke_device(name, p.get("device"))
                elif path != "/api/users/list":
                    return self._json({"error": "unknown"}, 404)
                return self._json({"users": users_public(load_remote())})
            if not self._is_local():
                # avy amin'ny internet : tsy azo kasihina ny dossier ao amin'ny PC
                if path in ("/api/open-folder", "/api/choose-folder"):
                    return self._json({"error": "local only"}, 403)
                if path == "/api/download":
                    p["dir"] = remote_dir(self._owner() or "_")
            if path == "/api/info":
                info = get_info(p["url"])
                kind = "playlist" if info.get("_type") == "playlist" else "video"
                thumbs = info.get("thumbnails") or []
                entries = list(info.get("entries") or [])
                if kind == "playlist" and not thumbs and entries:
                    thumbs = entries[0].get("thumbnails") or []
                thumb = info.get("thumbnail") or (thumbs[-1].get("url") if thumbs else None)
                return self._json({"title": info.get("title") or p["url"], "kind": kind,
                                   "count": info.get("playlist_count"), "duration": info.get("duration_string"),
                                   "uploader": info.get("uploader") or info.get("channel"), "thumb": thumb})
            if path == "/api/entries":
                start = max(1, int(p.get("start") or 1))
                count = min(500, max(1, int(p.get("count") or 100)))
                return self._json(get_entries(p["url"], start, count))
            if path == "/api/download":
                if not (p.get("url") or "").strip():
                    return self._json({"error": "url"}, 400)
                return self._json(public(start_job(p, self._owner())))
            owner = self._owner()
            if path == "/api/retry":
                with jobs_lock:
                    j = jobs.get(p.get("id"))
                if j and owner is not None and j.get("owner") != owner:
                    j = None
                if not j:
                    return self._json({"error": "job"}, 404)
                return self._json([public(x) for x in retry_job(j, p.get("video"))])
            if path in ("/api/cancel", "/api/pause", "/api/resume"):
                with jobs_lock:
                    j = jobs.get(p.get("id"))
                    if j and owner is not None and j.get("owner") != owner:
                        j = None
                    ok = bool(j)
                    if j and path == "/api/cancel":
                        j["cancel"] = True
                        j["pause"] = False
                        if j["status"] == "paused":
                            j["status"] = "cancelled"
                    elif j and path == "/api/pause":
                        ok = pause_job(j)
                    elif j:
                        ok = resume_job(j)
                return self._json({"ok": ok})
            if path == "/api/clear":
                with jobs_lock:
                    for k in [k for k, j in jobs.items() if j["status"] in ("done", "partial", "error", "cancelled")
                              and (owner is None or j.get("owner") == owner)]:
                        del jobs[k]
                return self._json({"ok": True})
            if path == "/api/open-folder":
                open_folder(p.get("dir") or default_dir())
                return self._json({"ok": True})
            if path == "/api/choose-folder":
                return self._json({"dir": choose_folder(p.get("dir") or default_dir())})
            return self._json({"error": "unknown"}, 404)
        except Exception as e:  # noqa: BLE001
            msg = str(e).strip().splitlines()[-1] if str(e).strip() else repr(e)
            return self._json({"error": msg}, 500)


# ---------------------------------------------------------------- tunnel Cloudflare (accès Internet)
CLOUDFLARED = os.path.join(HERE, "bin", "cloudflared.exe" if sys.platform.startswith("win") else "cloudflared")
NO_WINDOW = 0x08000000 if sys.platform.startswith("win") else 0


def _gh_exe() -> str | None:
    import shutil
    for c in (shutil.which("gh"), r"C:\Program Files\GitHub CLI\gh.exe"):
        if c and os.path.isfile(c):
            return c
    return None


def publish_link(url: str, repo: str) -> bool:
    """Manoratra ny rohy ankehitriny ao amin'ny url.json (branche gh-pages) -> rohy GitHub tsy miova."""
    import base64
    gh = _gh_exe()
    if not gh or not repo:
        return False
    content = json.dumps({"url": url, "updated": int(time.time())}).encode()
    try:
        sha = subprocess.run([gh, "api", f"repos/{repo}/contents/url.json?ref=gh-pages", "--jq", ".sha"],
                             capture_output=True, text=True, timeout=30, creationflags=NO_WINDOW).stdout.strip()
        args = [gh, "api", "-X", "PUT", f"repos/{repo}/contents/url.json", "-f", "message=Mada: rohy vaovao",
                "-f", "branch=gh-pages", "-f", "content=" + base64.b64encode(content).decode()]
        if sha:
            args += ["-f", "sha=" + sha]
        r = subprocess.run(args, capture_output=True, text=True, timeout=60, creationflags=NO_WINDOW)
        return r.returncode == 0
    except Exception:  # noqa: BLE001
        return False


def tunnel_manager(port: int):
    """Mandefa cloudflared, maka ny rohy, mamerina azy raha maty (miova ny rohy -> avoaka indray)."""
    logdir = os.path.join(HERE, "logs")
    os.makedirs(logdir, exist_ok=True)
    if sys.platform.startswith("win"):  # tunnel taloha tavela (service novonoina an-keriny)
        try:
            subprocess.run(["powershell", "-NoProfile", "-Command",
                        "Get-CimInstance Win32_Process -Filter \"Name='cloudflared.exe'\" | Where-Object { $_.ExecutablePath -like '*MadaVideoDownloader*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"],
                       creationflags=NO_WINDOW, timeout=30, capture_output=True)
        except (OSError, subprocess.SubprocessError):
            pass  # PC miadana rehefa vao mirehitra: alefa ihany ny tunnel
    backoff = 5
    while True:
        r = load_remote()
        if not r.get("tunnel") or not os.path.isfile(CLOUDFLARED):
            time.sleep(60)
            continue
        log = os.path.join(logdir, "cloudflared.log")
        try:
            os.remove(log)
        except OSError:
            pass
        named = r.get("named_tunnel") or {}
        if named.get("config") and os.path.isfile(named["config"]) and named.get("url"):
            # tunnel manokana amin'ny domaine-nao (adiresy tsy miova)
            proc = subprocess.Popen([CLOUDFLARED, "tunnel", "--no-autoupdate", "--config", named["config"],
                                     "--logfile", log, "run"], creationflags=NO_WINDOW,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            url = named["url"].rstrip("/")
            with remote_lock:
                r = load_remote()
                changed = r.get("url") != url
                r["url"] = url
                save_remote(r)
            if changed:
                for _ in range(5):
                    if publish_link(url, r.get("pages_repo", "")):
                        break
                    time.sleep(30)
            proc.wait()
            time.sleep(backoff)
            backoff = min(300, backoff * 2)
            continue
        proc = subprocess.Popen([CLOUDFLARED, "tunnel", "--no-autoupdate", "--url", f"http://127.0.0.1:{port}",
                                 "--logfile", log], creationflags=NO_WINDOW,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        url = None
        for _ in range(60):
            time.sleep(1)
            try:
                m = re.search(r"https://[a-z0-9-]+\.trycloudflare\.com", open(log, encoding="utf-8", errors="ignore").read())
            except OSError:
                m = None
            if m:
                url = m.group(0)
                break
            if proc.poll() is not None:
                break
        if url:
            backoff = 5
            with remote_lock:
                r = load_remote()
                r["url"] = url
                save_remote(r)
            for _ in range(5):  # GitHub mety tsy tafiditra raha vao velona ny PC
                if publish_link(url, r.get("pages_repo", "")):
                    break
                time.sleep(30)
            proc.wait()  # mijanona eto raha mbola mandeha ny tunnel
        else:
            try:
                proc.kill()
            except Exception:  # noqa: BLE001
                pass
        time.sleep(backoff)
        backoff = min(300, backoff * 2)


# ---------------------------------------------------------------- démarrage
def ping(port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://{HOST}:{port}/api/ping", timeout=1.5) as r:
            return json.load(r).get("app") == "mada"
    except Exception:
        return False


def running_port() -> int | None:
    """Port an'ny Mada efa mandeha (raha misy)."""
    try:
        p = int(open(PORT_FILE).read().strip())
        if ping(p):
            return p
    except Exception:
        pass
    return BASE_PORT if ping(BASE_PORT) else None


class ExclusiveServer(ThreadingHTTPServer):
    allow_reuse_address = False  # tsy mizara port amin'ny app hafa
    daemon_threads = True

    def handle_error(self, request, client_address):
        if isinstance(sys.exc_info()[1], ConnectionError):
            return  # nakaton'ny navigateur (pause, pejy nakatona): tsy olana
        super().handle_error(request, client_address)

    def server_bind(self):
        import socket
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):  # Windows: tsy avela hisy app hafa haka ny port
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def make_server() -> ExclusiveServer:
    global PORT
    last = None
    for port in range(BASE_PORT, BASE_PORT + 20):
        try:
            srv = ExclusiveServer((HOST, port), Handler)
        except OSError as e:
            last = e
            continue
        # fanamarinana: tena antsika ve no mamaly amin'ity port ity?
        PORT = port
        try:
            with open(PORT_FILE, "w") as f:
                f.write(str(port))
        except OSError:
            pass
        return srv
    raise OSError(f"Aucun port libre ({BASE_PORT}-{BASE_PORT + 19}) : {last}")


def find_browser_app() -> list[str] | None:
    """Chrome / Edge en mode application (fenêtre sans barre d'adresse)."""
    cands = []
    if sys.platform.startswith("win"):
        for base in (os.environ.get("PROGRAMFILES", ""), os.environ.get("PROGRAMFILES(X86)", ""),
                     os.environ.get("LOCALAPPDATA", "")):
            cands += [os.path.join(base, "Google", "Chrome", "Application", "chrome.exe"),
                      os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe")]
    elif sys.platform == "darwin":
        cands += ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                  "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
    else:
        cands += ["/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser", "/usr/bin/microsoft-edge"]
    for c in cands:
        if c and os.path.isfile(c):
            return [c]
    return None


def open_ui(port: int):
    url = f"http://{HOST}:{port}/"
    b = find_browser_app()
    if b:
        try:
            subprocess.Popen(b + [f"--app={url}", "--window-size=1000,860"])
            return
        except Exception:
            pass
    webbrowser.open(url)


def idle_watch(server):
    while True:
        time.sleep(30)
        with jobs_lock:
            busy = any(j["status"] in ("queued", "downloading") for j in jobs.values())
        if not busy and time.time() - last_seen > IDLE_EXIT:
            server.shutdown()
            return


def main(open_browser=True, keep_alive=False):
    port = running_port()
    if port:
        if open_browser:
            open_ui(port)
        return
    server = make_server()
    threading.Thread(target=cleanup_remote_files, daemon=True).start()
    if not keep_alive:  # mode "service" (démarrage avec Windows) : tsy mijanona ho azy
        threading.Thread(target=idle_watch, args=(server,), daemon=True).start()
    else:  # service: tunnel Cloudflare raha navelona
        threading.Thread(target=tunnel_manager, args=(PORT,), daemon=True).start()
    if open_browser:
        threading.Timer(0.3, open_ui, args=(PORT,)).start()
    try:
        server.serve_forever()
    finally:
        try:
            os.remove(PORT_FILE)
        except OSError:
            pass


if __name__ == "__main__":
    main(open_browser="--no-browser" not in sys.argv and "--service" not in sys.argv,
         keep_alive="--service" in sys.argv)
