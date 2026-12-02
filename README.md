# Mada Video Downloader

Fitaovana maimaim-poana hampidinana video sy playlist manontolo amin'ny kalitao rehetra, toy ny 4K Video Downloader.
Miorina amin'ny [yt-dlp](https://github.com/yt-dlp/yt-dlp).

## Ny azony atao

- Video tokana, playlist manontolo, na video voafidy ao anaty playlist (oh: `1-10,15`)
- Kalitao: 144p, 240p, 360p, 480p, 720p, 1080p, 2K, 4K, 8K, na Best
- Audio fotsiny: MP3 320 kbps na M4A
- Format: MP4, MKV, WEBM
- Sous-titres (tafiditra ao anaty video raha MP4/MKV)
- Manohy ny téléchargement tapaka
- YouTube, Facebook, TikTok, Vimeo, Instagram, X ary tranonkala an-jatony hafa
- ffmpeg efa tafiditra ho azy (tsy mila apetraka)

## Fampiasana haingana (.exe)

Alaivo ao amin'ny [Releases](https://github.com/randnjara/mada-video-downloader/releases) ny fichier mifanaraka amin'ny solosainao (Windows, macOS, Linux), dia sokafy.

## Fampiasana miaraka amin'ny Python

```bash
git clone https://github.com/randnjara/mada-video-downloader.git
cd mada-video-downloader
pip install -r requirements.txt

# Interface
python app.py

# Ligne de commande
python cli.py "https://www.youtube.com/playlist?list=XXXX" -q 1080p
python cli.py URL -q 4k -f mkv --subs
python cli.py URL --audio --audio-format mp3
python cli.py URL --items 1-10,15
```

Safidy rehetra: `python cli.py -h`

## Fanamboarana .exe

Rehefa misy tag vaovao (oh: `git tag v1.0.0 && git push --tags`), ny GitHub Actions no manamboatra ho azy ny `.exe` ho an'ny Windows, macOS ary Linux ary mametraka azy ao amin'ny Releases.

## Fanavaozana

Raha tsy mandeha intsony ny site iray, havaozy ny yt-dlp:

```bash
pip install -U yt-dlp
```

## Fampitandremana

Ampiasao amin'ny video anananao zo na avela hampidinina ihany ity fitaovana ity, ary hajao ny fepetran'ny tranonkala tsirairay.

## License

MIT © randnjara
