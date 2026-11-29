# Per-VM settings
# Loads the advanced-controls module, then VM_IPS, VM_MEMORY and VM_CPUS.
# Loaded in order by the Vagrantfile (require_relative); see vagrant/README.md.

require_relative '../provision/advanced/vagrant_advanced'

VM_IPS = {
  dc01_hardened: ENV.fetch('DC01_HARDENED_IP', '172.29.128.21'),
  win_member: ENV.fetch('WIN_MEMBER_IP', '172.29.128.31')
}

VM_MEMORY = {
  dc01_hardened: ENV.fetch('DC01_HARDENED_MEMORY', 4096).to_i,
  win_member: ENV.fetch('WIN_MEMBER_MEMORY', AdvancedControls.enabled? ? 4096 : 2048).to_i
}

VM_CPUS = {
  dc01_hardened: ENV.fetch('DC01_HARDENED_CPUS', 2).to_i,
  win_member: ENV.fetch('WIN_MEMBER_CPUS', 2).to_i
}
