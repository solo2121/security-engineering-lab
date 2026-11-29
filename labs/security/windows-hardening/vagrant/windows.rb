# Windows guest helpers
# WinRM communicator and the static-IP provisioner.
# Loaded in order by the Vagrantfile (require_relative); see vagrant/README.md.

def configure_windows_comm(vm, user, pass, boot_timeout = 7200, winrm_timeout = 3600)
  vm.vm.communicator = "winrm"
  vm.vm.guest = :windows
  vm.vm.boot_timeout = boot_timeout
  vm.winrm.username = user
  vm.winrm.password = pass
  vm.winrm.transport = :plaintext
  vm.winrm.port = 5985
  vm.winrm.retry_limit = 240
  vm.winrm.retry_delay = 30
  vm.winrm.timeout = winrm_timeout
  vm.winrm.basic_auth_only = true

  vm.vm.provider :virtualbox do |vb|
    vb.customize ["modifyvm", :id, "--natdnshostresolver1", "on"]
    vb.customize ["modifyvm", :id, "--natdnsproxy1", "on"]
  end
end

# Static IP: same 5-method adapter-detection pattern used by the AD base
# lab, trimmed to the two providers this lab actually supports.
def configure_windows_static_ip(vm, ip)
  vm.vm.provision "shell", name: "configure-static-ip", privileged: true, run: "once", inline: <<-SHELL
    $ErrorActionPreference = 'Continue'
    if (Test-Path 'C:\\STATIC-IP-SET.txt') { exit 0 }

    $adapter = Get-NetAdapter | Where-Object { $_.Status -eq 'Up' -and $_.Name -notlike '*Loopback*' } | Select-Object -First 1
    if (-not $adapter) {
      $adapter = Get-NetAdapter -Name "Ethernet 1" -ErrorAction SilentlyContinue
    }
    if (-not $adapter) {
      Write-Host '[ERROR] No usable adapter found for static IP configuration'
      exit 1
    }

    Write-Host "[OK] Configuring $($adapter.Name) with static IP #{ip}"
    Remove-NetIPAddress -InterfaceIndex $adapter.ifIndex -Confirm:$false -ErrorAction SilentlyContinue
    New-NetIPAddress -InterfaceIndex $adapter.ifIndex -IPAddress "#{ip}" -PrefixLength 24 -ErrorAction SilentlyContinue
    Set-DnsClientServerAddress -InterfaceIndex $adapter.ifIndex -ServerAddresses "127.0.0.1","8.8.8.8"

    Set-Service WinRM -StartupType Automatic
    Start-Service WinRM
    winrm set winrm/config/service '@{AllowUnencrypted="true"}'
    winrm set winrm/config/service/auth '@{Basic="true"}'

    "Static IP set" | Out-File C:\\STATIC-IP-SET.txt -Force
    Write-Host "[OK] Static IP configuration complete"
  SHELL
end
