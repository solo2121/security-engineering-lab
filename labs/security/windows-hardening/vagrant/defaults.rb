# Machine defaults
# DEFAULT_CONFIG and WINDOWS_CONFIG, merged with per-VM overrides by providers.rb.
# Loaded in order by the Vagrantfile (require_relative); see vagrant/README.md.

# The Windows box is the one you build with tools/packer (see labs/boxes.rb).
# Override it with WIN2022_BOX.
WIN2022_BOX = ENV.fetch('WIN2022_BOX') do
  PROVIDER == :virtualbox ? 'gusztavvargadr/windows-server-2022-standard' : own_windows_box('windows-server-2022')
end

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
