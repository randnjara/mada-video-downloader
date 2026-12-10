# Mada Video Downloader

Fitaovana maimaim-poana hampidinana video sy playlist manontolo amin'ny kalitao rehetra, toy ny 4K Video Downloader.
Miorina amin'ny [yt-dlp](https://github.com/yt-dlp/yt-dlp).

| Mazava | Maizina |
|---|---|
| ![](docs/screenshot-light.png) | ![](docs/screenshot-dark.png) |

## Ny azony atao

- Video tokana, playlist manontolo, na video voafidy ao anaty playlist (oh: `1-10,15`)
- **Fisafidianana video**: rehefa vita ny analyse dia miseho ny lisitry ny video rehetra (sary, lohateny, faharetany). Afaka mamaritra ianao: Rehetra / Tsy misy / Avadiho, ny *N voalohany*, ny *N farany*, na *manomboka amin'ny… hatramin'ny…*. Misy koa fikarohana amin'ny lohateny sy fanavahana (lohateny, faharetany).

  ![Fisafidianana video](docs/screenshot-picker.jpg)
- Kalitao: 144p, 240p, 360p, 480p, 720p, 1080p, 2K, 4K, 8K, na Best
- Audio fotsiny: MP3 320 kbps na M4A
- Format: MP4, MKV, WEBM
- Sous-titres (tafiditra ao anaty video raha MP4/MKV)
- Manohy ny téléchargement tapaka
- YouTube, Facebook, TikTok, Vimeo, Instagram, X ary tranonkala an-jatony hafa
- ffmpeg efa tafiditra ho azy (tsy mila apetraka)
- Endrika maoderina, misy thème mazava sy maizina
- Fiteny 10: English, Français, Malagasy, Español, Português, Deutsch, Italiano, Русский, 中文, 日本語

## Alaivo

| Fitaovana | Fichier | Rohy |
|---|---|---|
| Windows 10/11 | `MadaVideoDownloader-Setup.exe` | [Alaivo](https://github.com/randnjara/mada-video-downloader/releases/latest/download/MadaVideoDownloader-Setup.exe) |
| macOS (Apple Silicon) | `MadaVideoDownloader.dmg` | [Alaivo](https://github.com/randnjara/mada-video-downloader/releases/latest/download/MadaVideoDownloader.dmg) |
| Android 7.0 sy ambony | `MadaVideo.apk` | [Alaivo](https://github.com/randnjara/mada-video-downloader/releases/latest/download/MadaVideo.apk) |

- **Windows**: sokafy ilay Setup, dia hisy raccourci eo amin'ny bureau sy ao amin'ny menu Démarrer.
- **macOS**: sokafy ilay `.dmg`, dia tariho ho any amin'ny *Applications* ilay app. Amin'ny fanokafana voalohany: clic droit → *Ouvrir*.
- **Android**: sokafy ilay `.apk`, ary ekeo ny "Installer des applications inconnues". Azo atao ihany koa ny manindry *Partager* ao amin'ny YouTube/TikTok/Facebook, dia misafidy *Mada Video*. Ao amin'ny `Download/MadaVideo` no hipetrahan'ny video.

### Raha sakanan'ny Windows ilay Setup (Smart App Control, "Erreur 4551")

Raha efa misy [Python](https://www.python.org/downloads/) ao amin'ny ordinateranao, alaivo ny [`install_python.py`](https://raw.githubusercontent.com/randnjara/mada-video-downloader/main/installer/install_python.py) dia ampandehano:

```
python install_python.py
```

Mamorona raccourci eo amin'ny bureau sy ao amin'ny menu Démarrer izy. Manavao ho azy koa ny app isaky ny manokatra azy.

Ao amin'ny Chrome/Edge no misokatra ny app (varavarankely manokana, toy ny [MeTube](https://github.com/alexta69/metube)): ny yt-dlp no miasa ao ambadika amin'ny `http://127.0.0.1:47815`. Azo atao koa ny manindry **Installer** ao amin'ny Chrome.

### Fidirana avy amin'ny internet (Tailscale Funnel)

Azo ampiasaina amin'ny téléphone na ordinateur rehetra, na aiza na aiza, ilay Mada mandeha ao amin'ny PC-nao:

```
tailscale funnel --bg --https=8443 http://127.0.0.1:47815
```

Ao amin'ny app eo amin'ny PC no hita ny rohy, ary eo no **mamorona compte** (anarana + tenimiafina) (karatra « Accès depuis Internet »). Raha avy amin'ny internet no miditra: mila compte, tsy azo kasihina ny dossier ao amin'ny PC, ary misy bokotra **« Enregistrer sur cet appareil »**. Hanajanonana azy: `tailscale funnel --https=8443 off`.

### Fanavaozana ho azy

- Isaky ny manokatra azy ny app dia mijery raha misy version vaovao, ary manontany anao raha hanavao.
- Ny GitHub dia mijery isan'andro raha misy yt-dlp vaovao. Raha misy, dia manamboatra version vaovao ho azy.
- Ao amin'ny Android, havaozina ho azy koa ny yt-dlp isaky ny manokatra ny app.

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

## Fanamboarana (ho an'ny mpamorona)

Ny GitHub Actions no manamboatra ny `.exe`, `.dmg` ary `.apk`. Izy no mametraka azy ireo ao amin'ny Releases rehefa:
- misy tag vaovao (oh: `git tag v1.2.0 && git push --tags`);
- misy yt-dlp vaovao (jerena isan'andro);
- tsindriana ny *Run workflow* ao amin'ny tabilao *Actions*.

## Fanavaozana

Raha tsy mandeha intsony ny site iray, havaozy ny yt-dlp:

```bash
pip install -U yt-dlp
```

## Fampitandremana

Ampiasao amin'ny video anananao zo na avela hampidinina ihany ity fitaovana ity, ary hajao ny fepetran'ny tranonkala tsirairay.

## License

MIT © randnjara
