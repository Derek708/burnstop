#define MyAppName "Burnstop"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Burnstop"
#define MyAppExeName "Burnstop.exe"

[Setup]
AppId={{B1E7C853-7D35-44ED-A4B7-92F28126798A}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={localappdata}\Programs\{#MyAppName}
DefaultGroupName={#MyAppName}
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=Burnstop-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\{#MyAppExeName}
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "desktopicon"; Description: "Crear un acceso directo en el escritorio"; GroupDescription: "Accesos directos:"; Flags: unchecked
Name: "startup"; Description: "Iniciar Burnstop con Windows"; GroupDescription: "Inicio automático:"; Flags: unchecked

[Files]
Source: "..\dist\Burnstop.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Burnstop"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\Burnstop"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "Burnstop"; ValueData: "{app}\{#MyAppExeName} --background"; Flags: uninsdeletevalue; Tasks: startup

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Abrir Burnstop"; Flags: nowait postinstall skipifsilent
