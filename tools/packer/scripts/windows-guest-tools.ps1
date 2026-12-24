# Baseline for every box. Keep it small: lab configuration belongs in the
# repository's provision/ scripts, not in the image.
$ErrorActionPreference = 'Stop'

# virtio network driver (the lab's VirtualBox config uses virtio NICs)
$cd = Get-Volume | Where-Object FileSystemLabel -eq 'PROVISION' | Select-Object -First 1
if (-not $cd) { throw 'PROVISION CD not found' }
pnputil /add-driver "$($cd.DriveLetter):\NetKVM\*.inf" /subdirs /install
if ($LASTEXITCODE -notin 0, 259, 3010) { throw "NetKVM driver install failed: $LASTEXITCODE" }

# VirtualBox Guest Additions, only when building the VirtualBox box
$vbox = Get-Volume | Where-Object DriveLetter |
  Where-Object { Test-Path "$($_.DriveLetter):\VBoxWindowsAdditions.exe" } |
  Select-Object -First 1
if ($vbox) {
  $root = "$($vbox.DriveLetter):"
  & "$root\cert\VBoxCertUtil.exe" add-trusted-publisher "$root\cert\vbox*.cer" --root "$root\cert\vbox*.cer"
  $p = Start-Process "$root\VBoxWindowsAdditions.exe" -ArgumentList '/S' -Wait -PassThru
  if ($p.ExitCode -notin 0, 3010) { throw "Guest Additions failed: $($p.ExitCode)" }
}

powercfg /setactive 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c
powercfg /change monitor-timeout-ac 0
