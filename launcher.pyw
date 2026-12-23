"""Lanceur Mada Video Downloader (mode Python).

Isaky ny manokatra:
  1. mijery ny version farany ao amin'ny GitHub ary manavao ny code raha misy vaovao;
  2. manavao ny yt-dlp indray mandeha isan-kerinandro (any ambadika);
  3. manokatra ny app.
"""
import io
import json
import os
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
import zipfile

REPO = "randnjara/mada-video-downloader"
HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, ".launcher.json")
SKIP = {"android", ".github", "installer", "docs", ".launcher.json", "version.py"}
NO_WINDOW = 0x08000000 if sys.platform.startswith("win") else 0


def console_python():
    exe = sys.executable
    alt = os.path.join(os.path.dirname(exe), "python.exe")
    return alt if exe.lower().endswith("pythonw.exe") and os.path.exists(alt) else exe


def load_state():
    try:
        with open(STATE, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save_state(s):
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(s, f, indent=2)


def parse(v):
    return tuple(int(p) if p.isdigit() else 0 for p in v.lstrip("v").split("-")[0].split("."))


def write_version(tag):
    with open(os.path.join(HERE, "version.py"), "w", encoding="utf-8") as f:
        f.write(f'VERSION = "{tag.lstrip("v")}"\n')


def pip_install(*args):
    subprocess.run([console_python(), "-m", "pip", "install", "-q", "--disable-pip-version-check", *args],
                   cwd=HERE, creationflags=NO_WINDOW, check=False)


def update_code(state):
    req = urllib.request.Request(f"https://api.github.com/repos/{REPO}/releases/latest",
                                 headers={"User-Agent": "MadaVideoDownloader", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=6) as r:
        tag = json.load(r)["tag_name"]
    current = state.get("version", "v0.0.0")
    if parse(tag) <= parse(current):
        return
    url = f"https://github.com/{REPO}/archive/refs/tags/{tag}.zip"
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "MadaVideoDownloader"}), timeout=60) as r:
        data = r.read()
    old_req = open(os.path.join(HERE, "requirements.txt"), encoding="utf-8").read() if os.path.exists(os.path.join(HERE, "requirements.txt")) else ""
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        root = z.namelist()[0].split("/")[0]
        for name in z.namelist():
            rel = name[len(root) + 1:]
            if not rel or rel.split("/")[0] in SKIP or name.endswith("/"):
                continue
            dest = os.path.join(HERE, *rel.split("/"))
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            tmp = dest + ".new"
            with z.open(name) as src, open(tmp, "wb") as out:
                shutil.copyfileobj(src, out)
            os.replace(tmp, dest)
    new_req = open(os.path.join(HERE, "requirements.txt"), encoding="utf-8").read()
    if new_req != old_req:
        pip_install("-r", "requirements.txt")
    state["version"] = tag
    write_version(tag)
    save_state(state)


LOCK = os.path.join(HERE, ".updating")
ERROR_LOG = os.path.join(HERE, "error.log")


def pid_alive(pid: int) -> bool:
    if sys.platform.startswith("win"):
        import ctypes

        h = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        code = ctypes.c_ulong()
        ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(code))
        ctypes.windll.kernel32.CloseHandle(h)
        return code.value == 259  # STILL_ACTIVE
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def wait_previous_update(timeout=180):
    """Raha mbola misy fanavaozana yt-dlp mandeha (app nakatona an-keriny), andrasana ho vita."""
    try:
        pid = int(open(LOCK).read().strip())
    except Exception:
        return
    end = time.time() + timeout
    while pid_alive(pid) and time.time() < end:
        time.sleep(1)
    try:
        os.remove(LOCK)
    except OSError:
        pass


def update_ytdlp(state):
    if time.time() - state.get("ytdlp_checked", 0) < 7 * 86400:
        return
    p = subprocess.Popen([console_python(), "-m", "pip", "install", "-q", "--disable-pip-version-check",
                          "-U", "yt-dlp[default]", "deno"], cwd=HERE, creationflags=NO_WINDOW)
    with open(LOCK, "w") as f:
        f.write(str(p.pid))
    p.wait()
    try:
        os.remove(LOCK)
    except OSError:
        pass
    state["ytdlp_checked"] = time.time()
    save_state(state)


def restart():
    """Averina alefa ny launcher ao anaty process vaovao rehefa avy nanavao bibliothèque.

    Tsy azo atao ny mamafa ny yt_dlp ao amin'ny sys.modules dia manao import indray: roa heny ny patch
    ataony amin'ny urllib3 ka lasa « 'Urllib3PercentREOverride' object has no attribute 'sub' »."""
    env = dict(os.environ, MADA_RESTARTED="1")
    subprocess.Popen([sys.executable, os.path.abspath(__file__), *sys.argv[1:]], cwd=HERE, env=env)
    sys.exit(0)


def show_message(title, text):
    try:
        import tkinter as tk
        from tkinter import messagebox

        r = tk.Tk()
        r.withdraw()
        messagebox.showerror(title, text)
        r.destroy()
    except Exception:
        pass


def repair_window(fn):
    """Varavarankely kely 'Réparation…' raha mbola manamboatra ny bibliothèque."""
    import tkinter as tk

    r = tk.Tk()
    r.title("Mada Video Downloader")
    r.geometry("380x110")
    r.resizable(False, False)
    tk.Label(r, text="Réparation / mise à jour des composants…\nVeuillez patienter.", font=("Segoe UI", 11)).pack(expand=True)
    t = threading.Thread(target=fn, daemon=True)
    t.start()

    def check():
        if t.is_alive():
            r.after(300, check)
        else:
            r.destroy()

    r.after(300, check)
    r.mainloop()


def start_app():
    if "--tk" in sys.argv:  # endrika taloha (Tkinter)
        import app

        app.App().mainloop()
        return
    # endrika vaovao: pejy web ao amin'ny Chrome/Edge (toy ny MeTube)
    import web_server

    # mada://start (avy amin ny pejy "Démarrer") na --no-browser: service ihany, tsy misokatra varavarankely vaovao
    service = "--service" in sys.argv  # mandeha miaraka amin'ny Windows, tsy mijanona
    no_browser = service or "--no-browser" in sys.argv or any(a.lower().startswith("mada:") for a in sys.argv[1:])
    web_server.main(open_browser=not no_browser, keep_alive=service)


def setup_log():
    """pythonw (raccourci) tsy manana console: alefa any amin'ny app.log ny hafatra rehetra."""
    if sys.stdout is None or sys.stderr is None:
        path = os.path.join(HERE, "app.log")
        try:
            if os.path.getsize(path) > 2_000_000:
                os.replace(path, path + ".old")
        except OSError:
            pass
        f = open(path, "a", encoding="utf-8", buffering=1)
        sys.stdout = sys.stdout or f
        sys.stderr = sys.stderr or f
        f.write(f"\n===== {time.strftime('%Y-%m-%d %H:%M:%S')} start =====\n")
        try:
            import faulthandler

            faulthandler.enable(f)
        except Exception:
            pass


def main():
    sys.path.insert(0, HERE)
    os.chdir(HERE)
    setup_log()
    wait_previous_update()
    state = load_state()
    try:
        update_code(state)
    except Exception:
        pass  # tsy misy internet: alefa ihany ny version efa misy
    try:
        import core  # noqa: F401  (manamarina fa tsy simba ny bibliothèque)
        import yt_dlp

        yt_dlp.YoutubeDL  # noqa: B018  (tsy maintsy misy: raha tsy izany, simba ny yt-dlp)
    except Exception:
        # bibliothèque simba na tsy feno: amboarina ho azy
        repair_window(lambda: pip_install("--force-reinstall", "--no-deps", "yt-dlp[default]")
                      or pip_install("-r", "requirements.txt"))
        if not os.environ.get("MADA_RESTARTED"):
            restart()
    # fanavaozana yt-dlp (indray mandeha isan-kerinandro) ALOHA ny hanokafana ny app,
    # mba tsy hisy fanavaozana mandritra ny téléchargement
    if time.time() - state.get("ytdlp_checked", 0) >= 7 * 86400:
        repair_window(lambda: update_ytdlp(state))
        if not os.environ.get("MADA_RESTARTED"):
            restart()
    try:
        start_app()
    except Exception:
        import traceback

        err = traceback.format_exc()
        with open(ERROR_LOG, "w", encoding="utf-8") as f:
            f.write(err)
        show_message("Mada Video Downloader",
                     "Impossible de démarrer l'application.\n\n" + err.strip().splitlines()[-1] +
                     f"\n\nDétails : {ERROR_LOG}")


if __name__ == "__main__":
    main()
