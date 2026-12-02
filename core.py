"""Mada Video Downloader - moteur (miorina amin'ny yt-dlp)."""
from __future__ import annotations

import os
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
    ff = ffmpeg_path()
    if ff:
        ydl_opts["ffmpeg_location"] = ff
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
    with yt_dlp.YoutubeDL({"quiet": True, "extract_flat": "in_playlist", "skip_download": True}) as ydl:
        return ydl.extract_info(url, download=False) or {}


def download(
    opts: DownloadOptions,
    progress_hook: Optional[Callable[[dict], None]] = None,
    logger=None,
) -> int:
    with yt_dlp.YoutubeDL(build_ydl_opts(opts, progress_hook, logger)) as ydl:
        return ydl.download([opts.url])
