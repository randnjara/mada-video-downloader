"""Fanavaozana ho azy: mijery ny GitHub Releases ary mampiditra ny version vaovao."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import urllib.request
import webbrowser

try:
    from version import VERSION
except ImportError:  # mandeha avy amin'ny code loharano
    VERSION = "0.0.0-dev"

REPO = "randnjara/mada-video-downloader"
API = f"https://api.github.com/repos/{REPO}/releases/latest"
RELEASES_PAGE = f"https://github.com/{REPO}/releases/latest"


def _parse(v: str) -> tuple:
    out = []
    for p in v.lstrip("v").split("-")[0].split("."):
        out.append(int(p) if p.isdigit() else 0)
    return tuple(out)


def check() -> dict | None:
    """Mamerina ny release vaovao raha misy, raha tsy izany None."""
    # mode Python (launcher.pyw): ny lanceur no manavao ny code
    if VERSION.endswith("-dev") or not getattr(sys, "frozen", False):
        return None
    req = urllib.request.Request(API, headers={"User-Agent": "MadaVideoDownloader", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=10) as r:
        data = json.load(r)
    if _parse(data.get("tag_name", "0")) > _parse(VERSION):
        return data
    return None


def _asset(release: dict, suffix: str) -> str | None:
    for a in release.get("assets", []):
        if a["name"].lower().endswith(suffix):
            return a["browser_download_url"]
    return None


def install(release: dict, on_progress=None) -> bool:
    """Windows: alaina ny Setup.exe ary apetraka mangina. Hafa: sokafana ny pejy."""
    if sys.platform.startswith("win"):
        url = _asset(release, "setup.exe")
        if url:
            path = os.path.join(tempfile.gettempdir(), "MadaVideoDownloader-Setup.exe")

            def hook(blocks, bs, total):
                if on_progress and total > 0:
                    on_progress(min(100, blocks * bs * 100 / total))

            urllib.request.urlretrieve(url, path, hook)
            subprocess.Popen([path, "/SILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/RESTARTAPPLICATIONS"], close_fds=True)
            return True  # tokony hikatona ny app mba hahafahana manolo azy
    elif sys.platform == "darwin":
        url = _asset(release, ".dmg")
        if url:
            webbrowser.open(url)
            return False
    webbrowser.open(RELEASES_PAGE)
    return False
