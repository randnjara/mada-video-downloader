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


_VID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")


def mix_to_video(url: str) -> str:
    """Rohy « Mix » YouTube (list=RD...) -> ilay video iray ihany.

    Tsy playlist tena izy ny Mix fa lisitra mamorona ho azy (hira 50-350+), ka raha
    misy mizara rohy Mix dia ilay hira voalohany ihany no tadiaviny.
    Tsy kitihina ny RDCLAK (album / playlist YouTube Music voafetra)."""
    try:
        u = urllib.parse.urlsplit(url.strip())
    except ValueError:
        return url
    host = (u.hostname or "").lower()
    if not (host.endswith("youtube.com") or host == "youtu.be"):
        return url
    q = urllib.parse.parse_qs(u.query)
    lst = (q.get("list") or [""])[0]
    if not lst.startswith("RD") or lst.startswith("RDCLAK"):
        return url
    vid = (q.get("v") or [""])[0]
    if host == "youtu.be":
        vid = vid or u.path.strip("/")
    if not _VID_RE.match(vid) and _VID_RE.match(lst[-11:]):
        vid = lst[-11:]  # RD<id>, RDAMVM<id>, RDEM...<id>
    return f"https://www.youtube.com/watch?v={vid}" if _VID_RE.match(vid) else url


def normalize_url(url: str) -> str:
    """Rohy chaîne @handle -> /channel/UC... (misy chaîne alefan'ny YouTube any amin'ny adiresy maty)."""
    url = mix_to_video(url)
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
    opts: dict = {"color": {"stdout": "no_color", "stderr": "no_color"}}  # hafatra tsy misy code couleur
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


# Rehefa manakana ny YouTube ("Sign in to confirm you're not a bot"), andramana amin'ny fomba hafa
FALLBACK = {"extractor_args": {"youtube": {"player_client": ["android_vr", "default"]}}}
BOT_MARKERS = ("confirm you", "not a bot", "page needs to be reloaded")


def _is_bot_error(text: str) -> bool:
    t = (text or "").lower()
    return any(m in t for m in BOT_MARKERS)


def get_info(url: str) -> dict:
    """Maka ny mombamomba ny video/playlist tsy mitelecharge."""
    # haingana: tsy jerena daholo ny video an'arivony ao anaty chaîne/playlist
    opts = {"quiet": True, "no_warnings": True, "extract_flat": "in_playlist", "skip_download": True,
            "playlistend": 1, "lazy_playlist": True, **_base_opts()}
    url = normalize_url(url)
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            return ydl.extract_info(url, download=False) or {}
    except yt_dlp.utils.DownloadError as e:
        if not _is_bot_error(str(e)):
            raise
    with yt_dlp.YoutubeDL({**opts, **FALLBACK}) as ydl:
        return ydl.extract_info(url, download=False) or {}


def get_entries(url: str, start: int = 1, count: int = 100) -> dict:
    """Lisitry ny video ao anaty playlist/chaîne, isaky ny ampahany (start = 1, 101, 201...)."""
    opts = {"quiet": True, "no_warnings": True, "extract_flat": "in_playlist", "skip_download": True,
            "playliststart": start, "playlistend": start + count - 1, **_base_opts()}
    url = normalize_url(url)

    def run(o):
        with yt_dlp.YoutubeDL(o) as ydl:
            return ydl.extract_info(url, download=False) or {}

    try:
        info = run(opts)
    except yt_dlp.utils.DownloadError as e:
        if not _is_bot_error(str(e)):
            raise
        info = run({**opts, **FALLBACK})
    out = []
    for i, e in enumerate(info.get("entries") or []):
        if not e:
            continue
        thumbs = e.get("thumbnails") or []
        thumb = e.get("thumbnail") or (thumbs[0].get("url") if thumbs else None)
        dur = e.get("duration")
        out.append({
            "index": e.get("playlist_index") or start + i,
            "id": e.get("id"),
            "title": e.get("title") or e.get("id") or "?",
            "duration": int(dur) if isinstance(dur, (int, float)) else None,
            "thumb": thumb,
        })
    return {"entries": out, "total": info.get("playlist_count"), "more": len(out) >= count}


def flat_map(url: str, items: str = "") -> dict:
    """{id: {index, title, url}} ho an'ny video ao anaty playlist (amin'ny laharana voafidy)."""
    opts = {"quiet": True, "no_warnings": True, "extract_flat": "in_playlist", "skip_download": True,
            "ignoreerrors": True, **_base_opts()}
    if items:
        opts["playlist_items"] = items
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(normalize_url(url), download=False) or {}
    entries = info.get("entries")
    # yt-dlp mamerina ny laharana tena izy ao amin'ny "requested_entries" (oh: [5, 8])
    requested = info.get("requested_entries") or []
    out = {}
    for i, e in enumerate(entries or [info]):
        if e and e.get("id"):
            idx = e.get("playlist_index") or (requested[i] if i < len(requested) else (i + 1 if entries else None))
            out[e["id"]] = {"index": idx, "title": e.get("title"), "url": e.get("url") or e.get("webpage_url")}
    return out


class _BotWatch:
    """Logger mpanelanelana: mitazona ny hafatra ary mahatsikaritra ny fanakanana YouTube."""

    def __init__(self, inner):
        self.inner, self.bot = inner, False

    def _fwd(self, name, msg):
        if _is_bot_error(msg):
            self.bot = True
        if self.inner is not None:
            getattr(self.inner, name)(msg)

    def debug(self, msg):
        self._fwd("debug", msg)

    def info(self, msg):
        self._fwd("info", msg)

    def warning(self, msg):
        self._fwd("warning", msg)

    def error(self, msg):
        self._fwd("error", msg)


def download(
    opts: DownloadOptions,
    progress_hook: Optional[Callable[[dict], None]] = None,
    logger=None,
) -> int:
    url = normalize_url(opts.url)
    watch = _BotWatch(logger)
    with yt_dlp.YoutubeDL(build_ydl_opts(opts, progress_hook, watch)) as ydl:
        code = ydl.download([url])
    if code != 0 and watch.bot:
        # fanandramana faharoa: tsy averina ireo efa tafidina (efa misy ilay fichier)
        if logger is not None:
            logger.info("↻ YouTube a demandé une vérification — nouvel essai avec une autre méthode…")
        ydl_opts = build_ydl_opts(opts, progress_hook, logger)
        ydl_opts.update(FALLBACK)
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            code = ydl.download([url])
    return code
