# win-member
# Domain-joined member server, defined only when LAB_PROFILE includes it (LAB_PROFILE=full).
# Loaded in order by the Vagrantfile (require_relative); see vagrant/README.md.

def define_win_member(config)
  if profile_includes?('win-member')
    config.vm.define "win-member" do |vm|
      vm.vm.box = "peru/windows-server-2022-standard-x64-eval"
      vm.vm.hostname = "win-member"
      vm.vm.synced_folder ".", "/vagrant", disabled: true

      configure_windows_comm(vm, "vagrant", "vagrant", 3600, 3600)
      configure_network(vm, VM_IPS[:win_member])
      configure_provider(vm, WINDOWS_CONFIG.merge(memory: VM_MEMORY[:win_member], disk_size: 40))
      configure_windows_static_ip(vm, VM_IPS[:win_member])

      vm.vm.provision "shell", name: "phase0-winrm-bootstrap", privileged: false, run: "once", inline: <<-SHELL
        Set-Service WinRM -StartupType Automatic -ErrorAction SilentlyContinue
        Start-Service WinRM -ErrorAction SilentlyContinue
        winrm set winrm/config/service '@{AllowUnencrypted="true"}' 2>$null
        winrm set winrm/config/service/auth '@{Basic="true"}' 2>$null
      SHELL

      vm.vm.provision "shell", name: "phase1-domain-join", privileged: false, inline: <<-SHELL
        if (Test-Path 'C:\\MEMBER-JOINED.txt') { exit 0 }
        Write-Host 'PHASE 1: DOMAIN JOIN'
        $securePass = ConvertTo-SecureString 'Passw0rd!' -AsPlainText -Force
        $cred = New-Object System.Management.Automation.PSCredential('#{DOMAIN_NETBIOS}\\Administrator', $securePass)
        Set-DnsClientServerAddress -InterfaceIndex (Get-NetAdapter | Where-Object Status -eq Up | Select-Object -First 1).ifIndex -ServerAddresses "#{VM_IPS[:dc01_hardened]}"
        try {
          Add-Computer -DomainName "#{DOMAIN_NAME}" -Credential $cred -Force -ErrorAction Stop
          "Domain joined" | Out-File C:\\MEMBER-JOINED.txt -Force
          Write-Host '[SUCCESS] Domain join complete, rebooting'
          shutdown /r /t 10 /f
        } catch {
          Write-Error "Domain join failed: $_"
          exit 1
        }
      SHELL

      vm.vm.provision :reload, name: "reboot-after-domain-join"

      vm.vm.provision "shell", name: "phase2-apply-baseline", privileged: true, inline: <<-'SHELL'
        if (Test-Path "C:\\MEMBER-FINAL.txt") { exit 0 }
        Write-Host "[*] Applying member-server hardening baseline"
        Set-SmbServerConfiguration -RequireSecuritySignature $true -Force
        Set-SmbClientConfiguration -RequireSecuritySignature $true -Force
        Set-MpPreference -DisableRealtimeMonitoring $false -ErrorAction SilentlyContinue
        Stop-Service -Name Spooler -Force -ErrorAction SilentlyContinue
        Set-Service -Name Spooler -StartupType Disabled -ErrorAction SilentlyContinue
        "Member baseline applied" | Out-File C:\\MEMBER-FINAL.txt -Force
        Write-Host "[SUCCESS] Member baseline complete"
      SHELL

      # Opt-in advanced controls (LAPS client, WEF collector, Sysmon,
      # Credential Guard). Keep this LAST: it needs the domain join to be done.
      AdvancedControls.apply_member(vm.vm, ADVANCED_SETTINGS)
    end
  end
end
