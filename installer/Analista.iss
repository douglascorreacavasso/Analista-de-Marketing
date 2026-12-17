#define AppVersion "0.7.0"
[Setup]
AppId={{08C80D1B-0F5E-4F92-9A1C-81A0E2EB0B60}
AppName=Analista de Marketing
AppVersion={#AppVersion}
AppPublisher=Douglas Corrêa Cavasso
DefaultDirName={localappdata}\Programs\Analista de Marketing
DefaultGroupName=Analista de Marketing
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist-installer
OutputBaseFilename=Instalar_Analista_de_Marketing_Windows_x64
SetupIconFile=..\identidade_visual\app.ico
UninstallDisplayIcon={app}\AnalistaDeMarketing.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
RestartApplications=no
UsePreviousAppDir=yes
[Languages]
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
[Files]
Source: "..\dist\AnalistaDeMarketing\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{autoprograms}\Analista de Marketing"; Filename: "{app}\AnalistaDeMarketing.exe"; IconFilename: "{app}\AnalistaDeMarketing.exe"
Name: "{autodesktop}\Analista de Marketing"; Filename: "{app}\AnalistaDeMarketing.exe"; Tasks: desktopicon
[Tasks]
Name: "desktopicon"; Description: "Criar atalho na área de trabalho"; Flags: unchecked
[Run]
Filename: "{app}\AnalistaDeMarketing.exe"; Description: "Abrir Analista de Marketing"; Flags: nowait postinstall skipifsilent
