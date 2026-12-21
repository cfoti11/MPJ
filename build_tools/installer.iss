; Installer di MPJ (si compila con Inno Setup 6: https://jrsoftware.org/isinfo.php)
[Setup]
AppName=MPJ - Music Production Journey
AppVersion=0.9.0-beta
DefaultDirName={localappdata}\Programs\MPJ
DefaultGroupName=MPJ
PrivilegesRequired=lowest
OutputDir=.
OutputBaseFilename=MPJ-Setup
SetupIconFile=mpj.ico
UninstallDisplayIcon={app}\MPJ.exe
Compression=lzma2
SolidCompression=yes

[Languages]
Name: "it"; MessagesFile: "compiler:Languages\Italian.isl"

[Tasks]
Name: "desktop"; Description: "Crea un'icona sul Desktop"

[Files]
Source: "dist\MPJ\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{group}\MPJ"; Filename: "{app}\MPJ.exe"
Name: "{userdesktop}\MPJ"; Filename: "{app}\MPJ.exe"; Tasks: desktop

[Run]
Filename: "{app}\MPJ.exe"; Description: "Avvia MPJ"; Flags: nowait postinstall skipifsilent
