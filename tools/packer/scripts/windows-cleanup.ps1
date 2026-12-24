$ErrorActionPreference = 'Continue'
Get-ScheduledTask -TaskName 'ServerManager' -ErrorAction SilentlyContinue | Disable-ScheduledTask
Dism.exe /online /Cleanup-Image /StartComponentCleanup /ResetBase
exit 0
