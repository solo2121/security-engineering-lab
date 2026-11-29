# Credentials and environment
# Default passwords, ADVANCED_SETTINGS, libvirt and WinRM environment, Vagrant version and input checks.
# Loaded in order by the Vagrantfile (require_relative); see vagrant/README.md.

VAGRANT_DEFAULT_PASSWORD = ENV.fetch("VAGRANT_DEFAULT_PASSWORD", "vagrant")
VAGRANT_UPDATED_PASSWORD = ENV.fetch("VAGRANT_UPDATED_PASSWORD", "Vagrant123!")

# Advanced controls (opt-in; see docs/advanced-controls.md). Reuses the lab's
# existing domain-admin credential, the same one phase1-domain-join uses.
ADVANCED_SETTINGS = {
  domain: DOMAIN_NAME,
  dc_ip: VM_IPS[:dc01_hardened],
  admin: 'Administrator',
  admin_password: ENV.fetch('HARDENED_DOMAIN_ADMIN_PASSWORD', 'Passw0rd!'),
  collector_fqdn: "win-member.#{DOMAIN_NAME}",
  collector: profile_includes?('win-member')
}.freeze

if PROVIDER == :libvirt
  ENV['LIBVIRT_DEFAULT_URI'] = 'qemu:///system'
  ENV['VAGRANT_LIBVIRT_SKIP_NETWORK_VALIDATION'] = 'true'
  ENV['VAGRANT_LIBVIRT_VALIDATE_XML'] = 'false'
end
ENV['VAGRANT_WINRM_TIMEOUT'] = '3600'

Vagrant.require_version ">= 2.2.0"

raise "Invalid domain name format" unless DOMAIN_NAME =~ /\A[a-z0-9.-]+\.[a-z]{2,}\z/i
raise "Invalid subnet format" unless LAB_SUBNET =~ /\A\d+\.\d+\.\d+\.\d+\/\d{1,2}\z/
