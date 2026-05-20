; =========================
; Generador de Pagos TEC
; Inno Setup Script
; =========================

[Setup]
AppName=Generador de Pagos TEC
AppVersion=1.0
AppPublisher=Instituto Tecnológico de Costa Rica
DefaultDirName={pf}\GeneradorPagosTEC
DefaultGroupName=Generador de Pagos TEC

OutputDir=.
OutputBaseFilename=Setup_AppPagos

Compression=lzma2
SolidCompression=yes
WizardStyle=modern

PrivilegesRequired=lowest
DisableProgramGroupPage=yes

; Opcional si luego haces logo.ico
; SetupIconFile=logo.ico

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "desktopicon"; Description: "Crear acceso directo en el escritorio"; GroupDescription: "Accesos directos:"

[Files]
; Empaqueta TODO lo que generó pyinstaller --onedir
Source: "dist\AppPagos\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Generador de Pagos TEC"; Filename: "{app}\AppPagos.exe"
Name: "{autodesktop}\Generador de Pagos TEC"; Filename: "{app}\AppPagos.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\AppPagos.exe"; Description: "Ejecutar Generador de Pagos"; Flags: nowait postinstall skipifsilent