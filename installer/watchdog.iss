#define AppVer "1.6.4"

[Setup]
AppId={{B6C1F2A4-7C1E-4E0B-9B5D-3F2A9C7D1E01}
AppName=Sleeping Watchdog
AppVersion={#AppVer}
AppVerName=Sleeping Watchdog {#AppVer}
AppPublisher=kubilay69
AppPublisherURL=https://github.com/kubilay69/sleeping-watchdog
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
UninstallDisplayName=Sleeping Watchdog
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "turkish"; MessagesFile: "compiler:Languages\Turkish.isl"

[Messages]
english.FinishedLabel=Sleeping Watchdog is installed. Your dog is napping next to the clock in the taskbar.%n%nIt barks when something looks wrong; click the dog to see what happened.%n%nNote: if this account isn't an administrator, sign out and back in once for full protection.
turkish.FinishedLabel=Sleeping Watchdog kuruldu. Köpek görev çubuğunun sağında, saatin yanında uyuyor.%n%nŞüpheli bir şey olursa havlar; ne olduğunu görmek için köpeğe tıklayın.%n%nNot: Bu hesap yönetici değilse, tam koruma için bir kez oturumu kapatıp açın.

[CustomMessages]
english.Preparing=Getting the dog ready...
turkish.Preparing=Bekçi köpeği ayarlanıyor...

[Files]
Source: "..\build\pyi\dist\Watchdog\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
Source: "setup-task.ps1"; DestDir: "{app}"; Flags: ignoreversion

[INI]
; The first run uses the language chosen in the installer
Filename: "{app}\install.ini"; Section: "setup"; Key: "language"; String: "{language}"

[UninstallDelete]
Type: files; Name: "{app}\install.ini"

[Run]
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File ""{app}\setup-task.ps1"" -Exe ""{app}\Watchdog.exe"""; Flags: runhidden waituntilterminated; StatusMsg: "{cm:Preparing}"

[UninstallRun]
Filename: "powershell.exe"; Parameters: "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File ""{app}\setup-task.ps1"" -Remove"; Flags: runhidden waituntilterminated; RunOnceId: "RemoveWatchdogTask"

[Code]
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  rc: Integer;
begin
  { Stop the running dog during an update so its files can be replaced }
  Exec(ExpandConstant('{sys}\taskkill.exe'), '/f /im Watchdog.exe', '', SW_HIDE, ewWaitUntilTerminated, rc);
  Result := '';
end;
