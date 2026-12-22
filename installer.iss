[Setup]
AppId={{7C1B9E52-4F0A-4D8E-9A63-2B5E8C4D1F70}
AppName=Pero
AppVersion=0.1.0
AppPublisher=Ronova
DefaultDirName={autopf}\Pero
DefaultGroupName=Pero
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
SetupIconFile=icon.ico
UninstallDisplayIcon={app}\Pero.exe
OutputDir=release
OutputBaseFilename=Pero-0.1.0-Setup
Compression=lzma2
SolidCompression=yes

[Tasks]
Name: desktopicon; Description: "Ярлык на рабочем столе"

[Files]
Source: "dist\Pero\*"; DestDir: "{app}"; Flags: recursesubdirs

[Icons]
Name: "{group}\Pero"; Filename: "{app}\Pero.exe"
Name: "{autodesktop}\Pero"; Filename: "{app}\Pero.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\Pero.exe"; Description: "Запустить Pero"; Flags: nowait postinstall skipifsilent
