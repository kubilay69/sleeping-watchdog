#define AppVer "1.4.0"

[Setup]
AppId={{B6C1F2A4-7C1E-4E0B-9B5D-3F2A9C7D1E01}
AppName=Watchdog
AppVersion={#AppVer}
AppVerName=Watchdog {#AppVer}
AppPublisher=Watchdog
DefaultDirName={autopf}\Watchdog
DisableProgramGroupPage=yes
DisableDirPage=yes
PrivilegesRequired=admin
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=..\dist
OutputBaseFilename=Watchdog-Setup
SetupIconFile=watchdog.ico
UninstallDisplayIcon={app}\Watchdog.exe
UninstallDisplayName=Watchdog (bekçi köpeği)
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "turkish"; MessagesFile: "compiler:Languages\Turkish.isl"

[Messages]
turkish.FinishedLabel=Watchdog kuruldu. Köpük görev çubuğunun sağında, saatin yanında uyuyor.%n%nŞüpheli bir şey olursa havlar; ne olduğunu görmek için köpeğe tıklayın.%n%nNot: Bu hesap yönetici değilse, tam koruma için bir kez oturumu kapatıp açın.

[Files]
Source: "..\build\pyi\dist\Watchdog\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
Source: "setup-task.ps1"; DestDir: "{app}"; Flags: ignoreversion

[Run]
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File ""{app}\setup-task.ps1"" -Exe ""{app}\Watchdog.exe"""; Flags: runhidden waituntilterminated; StatusMsg: "Bekçi köpeği ayarlanıyor..."

[UninstallRun]
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File ""{app}\setup-task.ps1"" -Remove"; Flags: runhidden waituntilterminated; RunOnceId: "RemoveWatchdogTask"

[Code]
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  rc: Integer;
begin
  { Güncelleme sırasında çalışan köpeği durdur ki dosyalar değiştirilebilsin }
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/f /im Watchdog.exe', '', SW_HIDE, ewWaitUntilTerminated, rc);
  Result := '';
end;
