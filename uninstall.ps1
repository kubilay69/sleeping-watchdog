# Removes the sign-in task and stops the running dog.
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin) {
    Start-Process powershell.exe -Verb RunAs -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`""
    exit
}
Stop-ScheduledTask -TaskName "Watchdog" -ErrorAction SilentlyContinue
Unregister-ScheduledTask -TaskName "Watchdog" -Confirm:$false -ErrorAction SilentlyContinue
$venvPyw = Join-Path $PSScriptRoot ".venv\Scripts\pythonw.exe"
Get-CimInstance Win32_Process -Filter "Name='pythonw.exe'" |
    Where-Object { $_.CommandLine -like "*watchdog.py*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Write-Host "Sleeping Watchdog removed. / Kaldırıldı."
