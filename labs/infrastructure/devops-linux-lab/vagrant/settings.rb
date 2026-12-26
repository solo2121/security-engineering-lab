# Run settings
# LAB_PROFILE, LAB_GUI, START_VMS and the other environment variables.
# Loaded in order by the Vagrantfile (require_relative); see vagrant/README.md.

# =============================================================================
# CONFIGURATION
# =============================================================================
LAB_PROFILE = ENV['LAB_PROFILE'] || 'minimal'
LAB_GUI = ENV.fetch('LAB_GUI', 'false').downcase == 'true'
START_VMS = ENV['START_VMS'] ? ENV['START_VMS'].split(',') : []
FAST_BOOT = ENV['FAST_BOOT'] || 'false'
K8S_API_HOST_PORT = ENV['K8S_API_HOST_PORT'] || '16443'
DEBUG = ENV['DEBUG'] || 'false'
CACHE_MODE = ENV['CACHE_MODE'] || 'zero'
# The Linux practice VMs (ubuntu-lab, rocky-lab, alma-lab) boot as
# clean systems for Linux+, LFCS and RHCSA study. LINUX_LAB_EXTRAS=true adds the
# DevOps setup back: base packages, /vagrant, lab.env and the Ansible SSH key.
LINUX_LAB_EXTRAS = ENV.fetch('LINUX_LAB_EXTRAS', 'false').downcase == 'true'
# The lab's own boxes are used on libvirt (see labs/boxes.rb). Override any of
# them to try another build, for example:
#   ROCKY_BOX=bento/rockylinux-9.6 ALMA_BOX=almalinux/9 vagrant up rocky-lab alma-lab
#
# Our boxes are not built for VirtualBox. There, Rocky 10 comes straight from
# dl.rockylinux.org (the registry entry for rockylinux/10 pointed to a deleted
# image) and is stored as the box "rocky10". ROCKY_BOX_URL picks another image.
ROCKY_IMAGE_BASE = 'https://dl.rockylinux.org/pub/rocky/10/images/x86_64'
ROCKY_VIRTUALBOX_URL = "#{ROCKY_IMAGE_BASE}/Rocky-10-Vagrant-Vbox.latest.x86_64.vagrant.virtualbox.box"
ROCKY_BOX = ENV['ROCKY_BOX'] || own_box('rocky-10', 'rocky10')
ROCKY_BOX_URL = ENV['ROCKY_BOX_URL'] || (ROCKY_BOX == 'rocky10' ? ROCKY_VIRTUALBOX_URL : nil)
ALMA_BOX = ENV['ALMA_BOX'] || own_box('almalinux-10', 'almalinux/10')
# Ubuntu 24.04 box for the cluster and practice VMs.
UBUNTU2404_BOX = ENV['UBUNTU2404_BOX'] || own_box('ubuntu-2404', 'bento/ubuntu-24.04')
