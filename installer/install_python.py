"""Installation Windows via Python (contourne Smart App Control).

Usage :  python install_python.py
- copie la dernière version depuis GitHub dans %LOCALAPPDATA%\\MadaVideoDownloader
- installe les dépendances
- crée les raccourcis Bureau + menu Démarrer (pythonw.exe, signé par Python)
"""
import io
import json
import os
import shutil
import subprocess
import sys
import urllib.request
import zipfile

REPO = "randnjara/mada-video-downloader"
SKIP = {"android", ".github", "installer", "docs"}
TARGET = os.path.join(os.environ["LOCALAPPDATA"], "MadaVideoDownloader")


class _Nothing:
    def __enter__(self):
        return None

    def __exit__(self, *a):
        return False


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    os.makedirs(TARGET, exist_ok=True)
    if len(sys.argv) >= 3 and sys.argv[1] == "--from":  # oh: --from <dossier> <tag>
        src_dir, tag = sys.argv[2], sys.argv[3]
        for item in os.listdir(src_dir):
            if item in SKIP or item.startswith(".") or item == "__pycache__":
                continue
            s_path, d_path = os.path.join(src_dir, item), os.path.join(TARGET, item)
            if os.path.isdir(s_path):
                shutil.copytree(s_path, d_path, dirs_exist_ok=True)
            else:
                shutil.copy2(s_path, d_path)
        data = None
    else:
        print("→ Version farany avy amin'ny GitHub…")
        req = urllib.request.Request(f"https://api.github.com/repos/{REPO}/releases/latest",
                                     headers={"User-Agent": "MadaVideoDownloader"})
        tag = json.load(urllib.request.urlopen(req, timeout=20))["tag_name"]
        data = urllib.request.urlopen(f"https://github.com/{REPO}/archive/refs/tags/{tag}.zip", timeout=120).read()
    with zipfile.ZipFile(io.BytesIO(data)) if data else _Nothing() as z:
        root = z.namelist()[0].split("/")[0] if z else ""
        for name in z.namelist() if z else []:
            rel = name[len(root) + 1:]
            if not rel or name.endswith("/") or rel.split("/")[0] in SKIP:
                continue
            dest = os.path.join(TARGET, *rel.split("/"))
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with z.open(name) as src, open(dest, "wb") as out:
                shutil.copyfileobj(src, out)
    with open(os.path.join(TARGET, "version.py"), "w", encoding="utf-8") as f:
        f.write(f'VERSION = "{tag.lstrip("v")}"\n')
    state_file = os.path.join(TARGET, ".launcher.json")
    try:
        state = json.load(open(state_file, encoding="utf-8"))
    except Exception:
        state = {}
    state["version"] = tag
    state.setdefault("ytdlp_checked", __import__("time").time())  # vao napetraka: efa vaovao
    with open(state_file, "w", encoding="utf-8") as f:
        json.dump(state, f)
    print(f"✓ {tag} → {TARGET}")

    print("→ Dépendances…")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--disable-pip-version-check",
                    "-r", os.path.join(TARGET, "requirements.txt")], check=True)

    # icône
    ico = os.path.join(TARGET, "icon.ico")
    from PIL import Image, ImageDraw
    img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((8, 8, 248, 248), radius=60, fill=(229, 57, 53, 255))
    d.polygon([(104, 52), (152, 52), (152, 120), (190, 120), (128, 186), (66, 120), (104, 120)], fill="white")
    d.rounded_rectangle((64, 198, 192, 214), radius=8, fill="white")
    img.save(ico, sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

    pythonw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
    launcher = os.path.join(TARGET, "launcher.pyw")
    ps = f"""
$s = New-Object -ComObject WScript.Shell
$targets = @([Environment]::GetFolderPath('Desktop'), (Join-Path ([Environment]::GetFolderPath('Programs')) ''))
foreach ($dir in $targets) {{
  $l = $s.CreateShortcut((Join-Path $dir 'Mada Video Downloader.lnk'))
  $l.TargetPath = '{pythonw}'
  $l.Arguments = '"{launcher}"'
  $l.WorkingDirectory = '{TARGET}'
  $l.IconLocation = '{ico}'
  $l.Description = 'Mada Video Downloader'
  $l.Save()
}}
"""
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps], check=True)
    print("✓ Raccourcis : Bureau + menu Démarrer")

    # Lien mada://start : la page "Démarrer" de l'app installée dans Chrome relance le service
    import winreg
    base = r"Software\Classes\mada"
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, base) as k:
        winreg.SetValueEx(k, None, 0, winreg.REG_SZ, "URL:Mada Video Downloader")
        winreg.SetValueEx(k, "URL Protocol", 0, winreg.REG_SZ, "")
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, base + r"\DefaultIcon") as k:
        winreg.SetValueEx(k, None, 0, winreg.REG_SZ, ico)
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, base + r"\shell\open\command") as k:
        winreg.SetValueEx(k, None, 0, winreg.REG_SZ, f'"{pythonw}" "{launcher}" --no-browser "%1"')
    print("✓ Lien mada:// (démarrage depuis l'app Chrome)")

    # Option --autostart : le service démarre avec Windows (l'app Chrome marche alors toujours)
    startup = os.path.join(os.environ["APPDATA"], r"Microsoft\Windows\Start Menu\Programs\Startup",
                           "Mada Video Downloader (service).lnk")
    if "--autostart" in sys.argv:
        ps2 = f"""
$s = New-Object -ComObject WScript.Shell
$l = $s.CreateShortcut('{startup}')
$l.TargetPath = '{pythonw}'
$l.Arguments = '"{launcher}" --service'
$l.WorkingDirectory = '{TARGET}'
$l.IconLocation = '{ico}'
$l.Description = 'Mada Video Downloader (service)'
$l.Save()
"""
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps2], check=True)
        print("✓ Démarrage automatique avec Windows")
    elif "--no-autostart" in sys.argv and os.path.exists(startup):
        os.remove(startup)
        print("✓ Démarrage automatique désactivé")


if __name__ == "__main__":
    main()
