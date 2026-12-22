# Machine defaults
# DEFAULT_CONFIG and WINDOWS_CONFIG, merged with per-VM overrides by providers.rb.
# Loaded in order by the Vagrantfile (require_relative); see vagrant/README.md.

# The peru evaluation box is published for libvirt only, so VirtualBox defaults
# to the gusztavvargadr box. Override with WIN2022_BOX (for example a box you built).
WIN2022_BOX = ENV.fetch('WIN2022_BOX', PROVIDER == :virtualbox ? 'gusztavvargadr/windows-server-2022-standard' : 'peru/windows-server-2022-standard-x64-eval')

DEFAULT_CONFIG = {
  memory: 1024,
  cpus: 1,
  disk_bus: "virtio",
  nic_model_type: "virtio",
  video_type: "vga",
  video_vram: 16384
}.freeze

WINDOWS_CONFIG = {
  memory: 2048,
  cpus: 2,
  disk_size: 60,
  nic_model_type: "e1000e",
  guest: :windows,
  communicator: "winrm",
  boot_timeout: 7200,
  video_type: "vga",
  video_vram: 16384
}.freeze
