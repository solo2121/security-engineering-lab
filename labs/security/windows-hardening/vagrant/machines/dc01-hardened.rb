# dc01-hardened
# Windows Server 2022 domain controller: AD promotion, hardening baseline, optional advanced controls.
# Loaded in order by the Vagrantfile (require_relative); see vagrant/README.md.

def define_dc01_hardened(config)
  config.vm.define "dc01-hardened", primary: true do |vm|
    vm.vm.box = "peru/windows-server-2022-standard-x64-eval"
    vm.vm.hostname = "dc01-hardened"
    vm.vm.synced_folder ".", "/vagrant", disabled: true

    configure_windows_comm(vm, "vagrant", "vagrant", 7200, 7200)
    configure_network(vm, VM_IPS[:dc01_hardened])
    configure_provider(vm, WINDOWS_CONFIG.merge(memory: VM_MEMORY[:dc01_hardened], disk_size: 60))
    configure_windows_static_ip(vm, VM_IPS[:dc01_hardened])

    vm.vm.provision "shell", name: "phase0-winrm-bootstrap", privileged: false, run: "once", inline: <<-SHELL
      Write-Host 'PHASE 0: WINRM BOOTSTRAP'
      Set-Service WinRM -StartupType Automatic -ErrorAction SilentlyContinue
      Start-Service WinRM -ErrorAction SilentlyContinue
      winrm set winrm/config/service '@{AllowUnencrypted="true"}' 2>$null
      winrm set winrm/config/service/auth '@{Basic="true"}' 2>$null
      netsh advfirewall firewall set rule group="Windows Remote Management" new enable=yes 2>$null
      Write-Host '[OK] WinRM bootstrap complete'
    SHELL

    vm.vm.provision "shell", name: "phase1-basic-setup", privileged: false, inline: <<-SHELL
      if (Test-Path 'C:\\DC-FINAL.txt') { exit 0 }
      Write-Host 'PHASE 1: BASIC SETUP'
      net user vagrant /active:yes 2>$null
      net localgroup administrators vagrant /add 2>$null
      Get-NetConnectionProfile | Set-NetConnectionProfile -NetworkCategory Private 2>$null
      Install-WindowsFeature AD-Domain-Services, RSAT-AD-PowerShell, RSAT-ADDS -IncludeManagementTools 2>$null
      "Phase 1 completed" | Out-File C:\\PHASE1-COMPLETE.txt -Force
      Write-Host '[SUCCESS] Phase 1 complete!'
    SHELL

    vm.vm.provision :reload, name: "reboot-after-phase1"

    vm.vm.provision "shell", name: "phase2-ad-promotion", privileged: false, inline: <<-SHELL
      if (Test-Path 'C:\\DC-FINAL.txt') { exit 0 }
      if (-not (Test-Path 'C:\\PHASE1-COMPLETE.txt')) { exit 1 }
      Write-Host 'PHASE 2: AD PROMOTION (this will take a few minutes...)'
      Import-Module ADDSDeployment -ErrorAction SilentlyContinue
      if (-not (Get-Module ADDSDeployment)) {
        Install-WindowsFeature AD-Domain-Services -IncludeManagementTools
        Import-Module ADDSDeployment
      }
      $safeModePass = ConvertTo-SecureString 'Passw0rd!' -AsPlainText -Force
      try {
        Install-ADDSForest `
          -DomainName "#{DOMAIN_NAME}" `
          -DomainNetbiosName "#{DOMAIN_NETBIOS}" `
          -InstallDNS `
          -SafeModeAdministratorPassword $safeModePass `
          -Force `
          -NoRebootOnCompletion `
          -WarningAction SilentlyContinue `
          -ErrorAction Stop
        Write-Host '[SUCCESS] AD promotion complete!'
      } catch {
        Write-Error "AD promotion failed: $_"
        exit 1
      }
      "AD promoted" | Out-File C:\\AD-PROMOTED.txt -Force
      Write-Host 'Rebooting in 10 seconds...'
      shutdown /r /t 10 /f
    SHELL

    vm.vm.provision :reload, name: "reboot-after-ad-promotion"

    vm.vm.provision "shell", name: "phase3-winrm-stabilizer", privileged: true, inline: <<-SHELL
      Write-Host "Stabilizing WinRM after AD promotion..."
      Start-Sleep -Seconds 60
      Set-Service WinRM -StartupType Automatic
      Start-Service WinRM
      Write-Host "[OK] WinRM stabilized after AD promotion"
    SHELL

    # ========================================================================
    # PHASE 4 — CIS-BENCHMARK-INSPIRED HARDENING BASELINE
    #
    # Each control below is documented in docs/hardening-guide.md, cross-
    # referenced to the specific attack technique it mitigates in
    # ../active-directory/base/docs/attack-guide.md and the corresponding
    # detection in ../../../docs/guides/security/detection-and-blue-team.md.
    # This is a starting baseline, not a certified CIS Benchmark pass —
    # validate independently before treating it as a compliance artifact.
    # ========================================================================
    vm.vm.provision "shell", name: "phase4-hardening-baseline", privileged: true, inline: <<-'SHELL'
      $ErrorActionPreference = 'Continue'
      $LogFile = "C:\\HARDENING-BASELINE.log"
      function Log { param($msg) Write-Host $msg; Add-Content -Path $LogFile -Value $msg }

      if (Test-Path "C:\\DC-FINAL.txt") { Log "[INFO] Already hardened. Skipping."; exit 0 }
      if (-not (Test-Path "C:\\AD-PROMOTED.txt")) { Log "[INFO] AD not promoted yet. Exiting."; exit 0 }

      Log "[*] PHASE 4: HARDENING BASELINE"

      # --- Credential-theft / lateral-movement surface reduction ---
      Log "[*] Disabling LLMNR (mitigates Responder-style poisoning)"
      New-Item -Path "HKLM:\\SOFTWARE\\Policies\\Microsoft\\Windows NT\\DNSClient" -Force | Out-Null
      Set-ItemProperty -Path "HKLM:\\SOFTWARE\\Policies\\Microsoft\\Windows NT\\DNSClient" -Name "EnableMulticast" -Value 0 -Type DWord -Force

      Log "[*] Disabling NetBIOS over TCP/IP on all adapters (mitigates NBT-NS poisoning)"
      Get-WmiObject Win32_NetworkAdapterConfiguration | Where-Object { $_.TcpipNetbiosOptions -ne $null } | ForEach-Object {
        $_.SetTcpipNetbios(2) | Out-Null
      }

      Log "[*] Enforcing SMB signing (mitigates NTLM relay to SMB)"
      Set-SmbServerConfiguration -RequireSecuritySignature $true -Force
      Set-SmbClientConfiguration -RequireSecuritySignature $true -Force

      Log "[*] Restricting NTLM: auditing only in this MVP baseline (see hardening-guide.md before enforcing 'Deny All')"
      New-Item -Path "HKLM:\\SYSTEM\\CurrentControlSet\\Control\\Lsa\\MSV1_0" -Force | Out-Null
      Set-ItemProperty -Path "HKLM:\\SYSTEM\\CurrentControlSet\\Control\\Lsa\\MSV1_0" -Name "AuditReceivingNTLMTraffic" -Value 2 -Type DWord -Force
      Set-ItemProperty -Path "HKLM:\\SYSTEM\\CurrentControlSet\\Control\\Lsa\\MSV1_0" -Name "RestrictReceivingNTLMTraffic" -Value 1 -Type DWord -Force

      Log "[*] Requiring NTLMv2 only, refusing LM and NTLMv1 (mitigates NTLMv1/LM downgrade attacks)"
      Set-ItemProperty -Path "HKLM:\\SYSTEM\\CurrentControlSet\\Control\\Lsa" -Name "LmCompatibilityLevel" -Value 5 -Type DWord -Force

      # --- Service surface reduction ---
      Log "[*] Disabling Print Spooler service (mitigates PrintNightmare, CVE-2021-1675/34527)"
      Stop-Service -Name Spooler -Force -ErrorAction SilentlyContinue
      Set-Service -Name Spooler -StartupType Disabled -ErrorAction SilentlyContinue

      Log "[*] Disabling SMBv1 (legacy protocol, no modern reason to keep enabled)"
      Disable-WindowsOptionalFeature -Online -FeatureName SMB1Protocol -NoRestart -ErrorAction SilentlyContinue | Out-Null

      # --- Endpoint protection (opposite of the AD pentest lab's baseline) ---
      Log "[*] Ensuring Windows Defender real-time protection is ENABLED (not disabled, unlike the AD pentest lab)"
      Set-MpPreference -DisableRealtimeMonitoring $false -ErrorAction SilentlyContinue

      # --- Audit policy (matches docs/guides/security/detection-and-blue-team.md §1) ---
      Log "[*] Enabling key audit policy categories for downstream Sysmon/SIEM ingestion"
      auditpol /set /subcategory:"Kerberos Authentication Service" /success:enable /failure:enable
      auditpol /set /subcategory:"Kerberos Service Ticket Operations" /success:enable /failure:enable
      auditpol /set /subcategory:"Credential Validation" /success:enable /failure:enable
      auditpol /set /subcategory:"Directory Service Access" /success:enable /failure:enable
      auditpol /set /subcategory:"Directory Service Changes" /success:enable /failure:enable
      auditpol /set /subcategory:"Security Group Management" /success:enable /failure:enable
      auditpol /set /subcategory:"User Account Management" /success:enable /failure:enable
      auditpol /set /subcategory:"Logon" /success:enable /failure:enable
      auditpol /set /subcategory:"Certification Services" /success:enable /failure:enable

      Log "[*] Increasing Security event log size to reduce rollover before ingestion"
      wevtutil sl Security /ms:1073741824

      # --- Password / Kerberos policy ---
      Log "[*] Enforcing a stronger default domain password policy than the AD pentest lab's intentionally weak one"
      try {
        Set-ADDefaultDomainPasswordPolicy -Identity "#{DOMAIN_NAME}" `
          -ComplexityEnabled $true -MinPasswordLength 14 -MaxPasswordAge 90.00:00:00 `
          -MinPasswordAge 1.00:00:00 -LockoutThreshold 5 -LockoutDuration 00:15:00 `
          -LockoutObservationWindow 00:15:00 -ErrorAction Stop
        Log "[OK] Domain password policy hardened"
      } catch {
        Log "[WARN] Could not set domain password policy: $_"
      }

      "Hardening baseline applied" | Out-File C:\\HARDENING-APPLIED.txt -Force
      "DC hardening complete" | Out-File C:\\DC-FINAL.txt -Force
      Log "[SUCCESS] Phase 4 hardening baseline complete"
    SHELL

    # Opt-in advanced controls (LAPS, Sysmon, WEF source). Keep this LAST so
    # AD promotion and the hardening baseline have already run.
    AdvancedControls.apply_dc(vm.vm, ADVANCED_SETTINGS)
  end
end
