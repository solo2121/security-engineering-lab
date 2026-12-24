# Boxes built from tools/packer. Opt in with LAB_BOXES=solo2121 (libvirt only):
#   LAB_BOXES=solo2121 vagrant up kali
# Without it, every lab keeps its default boxes. See docs/guides/own-boxes.md.
# The catalogs are read from your copy of the repository. Vagrant only treats a
# web address as a catalog when the server calls it JSON, and
# raw.githubusercontent.com serves plain text. "git pull" gets new versions.
OWN_BOX_CATALOG = ENV.fetch('LAB_BOX_CATALOG') do
  "file://#{File.expand_path('../boxes', __dir__).gsub('%', '%25').gsub(' ', '%20')}"
end

# Linux boxes are public: Vagrant downloads them on the first "vagrant up".
OWN_LINUX_BOXES = {
  'UBUNTU2404_BOX' => 'ubuntu-2404',
  'ROCKY_BOX' => 'rocky-10',
  'ALMA_BOX' => 'almalinux-10',
  'KALI_BOX' => 'kali-rolling',
  'OPNSENSE_BOX' => 'opnsense'
}.freeze

# Windows boxes are never published. They are used only once added on this
# computer (tools/packer/get-windows-box.sh, or "vagrant box add").
OWN_WINDOWS_BOXES = {
  'WIN2022_BOX' => 'windows-server-2022',
  'WIN10_BOX' => 'windows-10'
}.freeze

if ENV['LAB_BOXES'] == 'solo2121'
  OWN_LINUX_BOXES.each { |var, name| ENV[var] ||= "solo2121/#{name}" }
  # The default Kali version pin does not exist for our own box.
  ENV['KALI_BOX_VERSION'] ||= '>= 0' if ENV['KALI_BOX'] == 'solo2121/kali-rolling'

  vagrant_home = ENV.fetch('VAGRANT_HOME', File.join(Dir.home, '.vagrant.d'))
  OWN_WINDOWS_BOXES.each do |var, name|
    # A VirtualBox copy of the same name is no use to libvirt.
    dir = File.join(vagrant_home, 'boxes', "solo2121-VAGRANTSLASH-#{name}")
    added = Dir.glob('**/libvirt/metadata.json', base: dir).any?
    ENV[var] ||= "solo2121/#{name}" if added
  end
end

# Tell Vagrant where to download one of our Linux boxes from.
def set_own_box_url(vm)
  owner, name = vm.vm.box.to_s.split('/', 2)
  return unless owner == 'solo2121' && OWN_LINUX_BOXES.value?(name)

  vm.vm.box_url = "#{OWN_BOX_CATALOG}/#{name}.json"
end
