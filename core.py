"""Mada Video Downloader - moteur (miorina amin'ny yt-dlp)."""
from __future__ import annotations

import json
import os
import re
import shutil
import sys
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from typing import Callable, Optional

import yt_dlp

QUALITIES = {
    "Best": None,
    "8K (4320p)": 4320,
    "4K (2160p)": 2160,
    "2K (1440p)": 1440,
    "1080p": 1080,
    "720p": 720,
    "480p": 480,
    "360p": 360,
    "240p": 240,
    "144p": 144,
}
VIDEO_FORMATS = ["mp4", "mkv", "webm"]
AUDIO_FORMATS = ["mp3", "m4a"]


def ffmpeg_path() -> Optional[str]:
    """Mitady ffmpeg: ilay ao anaty imageio-ffmpeg, raha tsy izany ilay ao amin'ny PATH."""
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def deno_path() -> Optional[str]:
    """Runtime JavaScript ilain'ny YouTube mba hahitana ny kalitao rehetra (4K...)."""
    exe = "deno.exe" if os.name == "nt" else "deno"
    bundled = os.path.join(getattr(sys, "_MEIPASS", ""), "bin", exe)  # app .exe / .dmg
    if getattr(sys, "frozen", False) and os.path.isfile(bundled):
        return bundled
    try:
        import deno

        return deno.find_deno_bin()
    except Exception:
        return shutil.which("deno")


_HANDLE_RE = re.compile(r"^https?://(?:www\.|m\.)?youtube\.com/(@[^/?#]+)(/[^?#]*)?", re.I)


def normalize_url(url: str) -> str:
    """Rohy chaîne @handle -> /channel/UC... (misy chaîne alefan'ny YouTube any amin'ny adiresy maty)."""
    m = _HANDLE_RE.match(url.strip())
    if not m:
        return url
    handle, tab = m.group(1), (m.group(2) or "").strip("/")
    try:
        body = json.dumps({
            "context": {"client": {"clientName": "WEB", "clientVersion": "2.20251120.00.00", "hl": "en"}},
            "query": urllib.parse.unquote(handle), "params": "EgIQAg%3D%3D",
        }).encode()
        req = urllib.request.Request("https://www.youtube.com/youtubei/v1/search?prettyPrint=false", data=body,
                                     headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.load(r)
    except Exception:
        return url
    want = "/" + urllib.parse.unquote(handle).lower()
    stack = [data]
    while stack:
        o = stack.pop()
        if isinstance(o, dict):
            c = o.get("channelRenderer")
            if c:
                base = c.get("navigationEndpoint", {}).get("browseEndpoint", {}).get("canonicalBaseUrl", "")
                if base.lower() == want:
                    return f"https://www.youtube.com/channel/{c['channelId']}" + (f"/{tab}" if tab else "/videos")
            stack.extend(o.values())
        elif isinstance(o, list):
            stack.extend(o)
    return url


def _base_opts() -> dict:
    opts: dict = {}
    d = deno_path()
    if d:
        opts["js_runtimes"] = {"deno": {"path": d}}
    ff = ffmpeg_path()
    if ff:
        opts["ffmpeg_location"] = ff
    return opts


@dataclass
class DownloadOptions:
    url: str
    output_dir: str = os.path.join(os.path.expanduser("~"), "Downloads", "MadaVideo")
    quality: str = "Best"
    container: str = "mp4"
    audio_only: bool = False
    audio_format: str = "mp3"
    playlist_items: str = ""  # oh: "1-10,15"
    no_playlist: bool = False
    subtitles: bool = False
    sub_langs: str = "fr,en,mg"
    extra: dict = field(default_factory=dict)


def _format_selector(opts: DownloadOptions) -> str:
    if opts.audio_only:
        return "bestaudio/best"
    h = QUALITIES.get(opts.quality)
    limit = f"[height<={h}]" if h else ""
    if opts.container == "mp4":
        return (
            f"bestvideo{limit}[ext=mp4]+bestaudio[ext=m4a]/"
            f"bestvideo{limit}+bestaudio/best{limit}/best"
        )
    return f"bestvideo{limit}+bestaudio/best{limit}/best"


def build_ydl_opts(
    opts: DownloadOptions,
    progress_hook: Optional[Callable[[dict], None]] = None,
    logger=None,
) -> dict:
    os.makedirs(opts.output_dir, exist_ok=True)
    template = os.path.join(
        opts.output_dir,
        "%(playlist_title|)s",
        "%(playlist_index&{} - |)s%(title)s.%(ext)s",
    )
    ydl_opts: dict = {
        "format": _format_selector(opts),
        "outtmpl": template,
        "continuedl": True,  # manohy ny téléchargement tapaka
        "ignoreerrors": True,  # tsy mijanona raha misy video iray tsy mety ao anaty playlist
        "noplaylist": opts.no_playlist,
        "windowsfilenames": True,
        "retries": 10,
        "fragment_retries": 10,
        "concurrent_fragment_downloads": 4,
        "postprocessors": [],
    }
    ydl_opts.update(_base_opts())
    if opts.playlist_items:
        ydl_opts["playlist_items"] = opts.playlist_items
    if progress_hook:
        ydl_opts["progress_hooks"] = [progress_hook]
    if logger:
        ydl_opts["logger"] = logger

    if opts.audio_only:
        pp = {"key": "FFmpegExtractAudio", "preferredcodec": opts.audio_format}
        if opts.audio_format == "mp3":
            pp["preferredquality"] = "320"
        ydl_opts["postprocessors"].append(pp)
        ydl_opts["postprocessors"].append({"key": "FFmpegMetadata"})
    else:
        ydl_opts["merge_output_format"] = opts.container
        ydl_opts["postprocessors"].append({"key": "FFmpegMetadata"})

    if opts.subtitles:
        ydl_opts.update(
            {
                "writesubtitles": True,
                "writeautomaticsub": True,
                "subtitleslangs": [s.strip() for s in opts.sub_langs.split(",") if s.strip()],
            }
        )
        if not opts.audio_only and opts.container in ("mp4", "mkv"):
            ydl_opts["postprocessors"].append({"key": "FFmpegEmbedSubtitle"})

    ydl_opts.update(opts.extra)
    return ydl_opts


def get_info(url: str) -> dict:
    """Maka ny mombamomba ny video/playlist tsy mitelecharge."""
    # haingana: tsy jerena daholo ny video an'arivony ao anaty chaîne/playlist
    opts = {"quiet": True, "extract_flat": "in_playlist", "skip_download": True,
            "playlistend": 1, "lazy_playlist": True, **_base_opts()}
    with yt_dlp.YoutubeDL(opts) as ydl:
        return ydl.extract_info(normalize_url(url), download=False) or {}


def download(
    opts: DownloadOptions,
    progress_hook: Optional[Callable[[dict], None]] = None,
    logger=None,
) -> int:
    with yt_dlp.YoutubeDL(build_ydl_opts(opts, progress_hook, logger)) as ydl:
        return ydl.download([normalize_url(opts.url)])
