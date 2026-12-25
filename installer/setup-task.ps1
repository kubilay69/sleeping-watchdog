# Called by Watchdog-Setup.exe (elevated). Registers the logon task for the signed-in user.
param([string]$Exe, [switch]$Remove)
$TaskName = "WatchdogApp"
$RegKey   = "HKLM:\SOFTWARE\Watchdog"
$EventLogReaders = "S-1-5-32-573"

if ($Remove) {
    Stop-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
    Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
    Get-Process Watchdog -ErrorAction SilentlyContinue | Stop-Process -Force
    $added = (Get-ItemProperty $RegKey -ErrorAction SilentlyContinue).AddedToEventLogReaders
    if ($added) { Remove-LocalGroupMember -SID $EventLogReaders -Member $added -ErrorAction SilentlyContinue }
    Remove-Item $RegKey -Recurse -ErrorAction SilentlyContinue
    exit 0
}

# The person sitting at the computer (not the admin account that approved the UAC prompt).
$user = (Get-CimInstance Win32_ComputerSystem).UserName
if (-not $user) { $user = "$env:USERDOMAIN\$env:USERNAME" }

# Lets a standard account read the Security / Defender logs. Read-only, no other rights.
try {
    Add-LocalGroupMember -SID $EventLogReaders -Member $user -ErrorAction Stop
    New-Item $RegKey -Force | Out-Null
    Set-ItemProperty $RegKey -Name AddedToEventLogReaders -Value $user
} catch { }  # already a member

$action    = New-ScheduledTaskAction -Execute $Exe -WorkingDirectory (Split-Path $Exe)
$trigger   = New-ScheduledTaskTrigger -AtLogOn -User $user
$principal = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Highest
$settings  = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries `
             -ExecutionTimeLimit ([TimeSpan]::Zero) -StartWhenAvailable -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName $TaskName -Description "Watchdog - security alerts" `
    -Action $action -Trigger $trigger -Principal $principal -Settings $settings -Force | Out-Null
Start-ScheduledTask -TaskName $TaskName
