# Generalize so each VM gets its own machine SID. Without this, a member server
# cloned from the same image as the domain controller can fail to join.
Set-Service WinRM -StartupType Disabled
& "$env:SystemRoot\System32\Sysprep\sysprep.exe" /generalize /oobe /mode:vm /shutdown /quiet /unattend:C:\Windows\Setup\sysprep-unattend.xml
