; Installateur Windows - mamorona raccourci eo amin'ny bureau sy menu Démarrer
#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif

[Setup]
AppId={{8C3F2A51-6D7B-4E1A-9F43-0A0DA0000001}
AppName=Mada Video Downloader
AppVersion={#AppVersion}
AppPublisher=randnjara
AppPublisherURL=https://github.com/randnjara/mada-video-downloader
DefaultDirName={localappdata}\Programs\Mada Video Downloader
DefaultGroupName=Mada Video Downloader
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=MadaVideoDownloader-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
RestartApplications=yes
UninstallDisplayIcon={app}\MadaVideoDownloader.exe

[Languages]
Name: "fr"; MessagesFile: "compiler:Languages\French.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "..\dist\MadaVideoDownloader\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Mada Video Downloader"; Filename: "{app}\MadaVideoDownloader.exe"
Name: "{group}\{cm:UninstallProgram,Mada Video Downloader}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Mada Video Downloader"; Filename: "{app}\MadaVideoDownloader.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\MadaVideoDownloader.exe"; Description: "{cm:LaunchProgram,Mada Video Downloader}"; Flags: nowait postinstall
