"""Mada Video Downloader - ligne de commande.

Ohatra:
    python cli.py "https://youtube.com/playlist?list=..." -q 1080p
    python cli.py URL --audio --audio-format mp3
    python cli.py URL --items 1-10,15 -f mkv --subs
"""
import argparse
import sys

from core import AUDIO_FORMATS, QUALITIES, VIDEO_FORMATS, DownloadOptions, download

QUALITY_ALIASES = {
    "best": "Best", "8k": "8K (4320p)", "4320p": "8K (4320p)",
    "4k": "4K (2160p)", "2160p": "4K (2160p)", "2k": "2K (1440p)", "1440p": "2K (1440p)",
    "1080p": "1080p", "720p": "720p", "480p": "480p", "360p": "360p", "240p": "240p", "144p": "144p",
}


def _hook(d):
    if d["status"] == "downloading":
        pct = d.get("_percent_str", "").strip()
        spd = d.get("_speed_str", "").strip()
        eta = d.get("_eta_str", "").strip()
        sys.stdout.write(f"\r  {pct}  {spd}  ETA {eta}      ")
        sys.stdout.flush()
    elif d["status"] == "finished":
        print(f"\n  ✓ {d.get('filename', '')}")


def main(argv=None):
    p = argparse.ArgumentParser(description="Mada Video Downloader (yt-dlp)")
    p.add_argument("url", help="Rohin'ny video na playlist")
    p.add_argument("-q", "--quality", default="best", choices=sorted(QUALITY_ALIASES), help="Kalitao")
    p.add_argument("-f", "--format", default="mp4", choices=VIDEO_FORMATS, help="Format video")
    p.add_argument("-o", "--output", default=None, help="Dossier hametrahana")
    p.add_argument("--audio", action="store_true", help="Audio fotsiny")
    p.add_argument("--audio-format", default="mp3", choices=AUDIO_FORMATS)
    p.add_argument("--items", default="", help="Video voafidy ao anaty playlist, oh: 1-10,15")
    p.add_argument("--no-playlist", action="store_true", help="Video tokana ihany na dia ao anaty playlist aza")
    p.add_argument("--subs", action="store_true", help="Sous-titres")
    p.add_argument("--sub-langs", default="fr,en,mg")
    a = p.parse_args(argv)

    opts = DownloadOptions(
        url=a.url,
        quality=QUALITY_ALIASES[a.quality],
        container=a.format,
        audio_only=a.audio,
        audio_format=a.audio_format,
        playlist_items=a.items,
        no_playlist=a.no_playlist,
        subtitles=a.subs,
        sub_langs=a.sub_langs,
    )
    if a.output:
        opts.output_dir = a.output
    print(f"Mada Video Downloader → {opts.output_dir}")
    return download(opts, _hook)


if __name__ == "__main__":
    sys.exit(main())
