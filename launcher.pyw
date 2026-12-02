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


def update_ytdlp(state):
    if time.time() - state.get("ytdlp_checked", 0) < 7 * 86400:
        return
    pip_install("-U", "yt-dlp[default]", "deno")
    state["ytdlp_checked"] = time.time()
    save_state(state)


def main():
    state = load_state()
    try:
        update_code(state)
    except Exception:
        pass  # tsy misy internet: alefa ihany ny version efa misy
    threading.Thread(target=lambda: update_ytdlp(state), daemon=True).start()
    sys.path.insert(0, HERE)
    os.chdir(HERE)
    import app
    app.App().mainloop()


if __name__ == "__main__":
    main()
