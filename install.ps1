# Watchdog'u kurar: oturum açılışında yönetici yetkisiyle otomatik başlar.
param([string]$ForUser = "$env:USERDOMAIN\$env:USERNAME")

$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Start-Process powershell.exe -Verb RunAs -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`" -ForUser `"$ForUser`""
    exit
}

$root = $PSScriptRoot
$py = Join-Path $root ".venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    python -m venv (Join-Path $root ".venv")
    & $py -m pip install --disable-pip-version-check -r (Join-Path $root "requirements.txt")
}
$pyw = Join-Path $root ".venv\Scripts\pythonw.exe"

$action    = New-ScheduledTaskAction -Execute $pyw -Argument "`"$root\watchdog.py`"" -WorkingDirectory $root
$trigger   = New-ScheduledTaskTrigger -AtLogOn -User $ForUser
$principal = New-ScheduledTaskPrincipal -UserId $ForUser -LogonType Interactive -RunLevel Highest
$settings  = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
             -ExecutionTimeLimit ([TimeSpan]::Zero) -StartWhenAvailable -MultipleInstances IgnoreNew

Register-ScheduledTask -TaskName "Watchdog" -Description "Bekçi köpeği - güvenlik uyarıları" `
    -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Force | Out-Null
Start-ScheduledTask -TaskName "Watchdog"
Write-Host "Watchdog kuruldu ve başlatıldı. Köpek görev çubuğunun sağında uyuyor."
