# Runs at first logon during the build. Opens WinRM so Packer can connect.
# Plaintext basic auth matches what the lab's Vagrantfiles use. Lab use only.
$ErrorActionPreference = 'Stop'
# Windows 10 and 11: Store app updates and automatic disk encryption both make
# sysprep fail at the end of the build, so turn them off first.
if ((Get-CimInstance Win32_OperatingSystem).ProductType -eq 1) {
  # "New-Item -Force" on a registry key that already exists tries to delete it
  # and fails, so only create the keys that are missing.
  $store = 'HKLM:\SOFTWARE\Policies\Microsoft\WindowsStore'
  $bitlocker = 'HKLM:\SYSTEM\CurrentControlSet\Control\BitLocker'
  foreach ($key in $store, $bitlocker) {
    if (-not (Test-Path $key)) { New-Item -Path $key -Force | Out-Null }
  }
  Set-ItemProperty -Path $store -Name AutoDownload -Value 2 -Type DWord
  Set-ItemProperty -Path $bitlocker -Name PreventDeviceEncryption -Value 1 -Type DWord
  powercfg /change standby-timeout-ac 0
}
Get-NetConnectionProfile | Set-NetConnectionProfile -NetworkCategory Private -ErrorAction SilentlyContinue
Enable-PSRemoting -Force -SkipNetworkProfileCheck
Set-Item WSMan:\localhost\Service\AllowUnencrypted $true
Set-Item WSMan:\localhost\Service\Auth\Basic $true
New-ItemProperty -Path 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System' -Name LocalAccountTokenFilterPolicy -Value 1 -PropertyType DWord -Force | Out-Null
netsh advfirewall firewall add rule name="WinRM-HTTP-Lab" dir=in action=allow protocol=TCP localport=5985 profile=any

# Keep the files sysprep needs later; the CD will be gone on first real boot.
New-Item -ItemType Directory -Force C:\Windows\Setup\Scripts | Out-Null
Copy-Item "$PSScriptRoot\sysprep-unattend.xml" C:\Windows\Setup\sysprep-unattend.xml -Force
Copy-Item "$PSScriptRoot\SetupComplete.cmd" C:\Windows\Setup\Scripts\SetupComplete.cmd -Force
