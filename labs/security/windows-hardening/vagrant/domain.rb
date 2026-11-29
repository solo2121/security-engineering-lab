# Domain constants
# DOMAIN_NAME, DOMAIN_NETBIOS, LAB_SUBNET and LAB_NET, each overridable from the environment.
# Loaded in order by the Vagrantfile (require_relative); see vagrant/README.md.

DOMAIN_NAME = ENV.fetch('HARDENED_DOMAIN_NAME', 'hardened.local')
DOMAIN_NETBIOS = ENV.fetch('HARDENED_DOMAIN_NETBIOS', 'HARDENED')
LAB_SUBNET = ENV.fetch('HARDENED_LAB_SUBNET', '172.29.128.0/24')
LAB_NET = ENV.fetch('HARDENED_LAB_NET', 'winhardening0')
