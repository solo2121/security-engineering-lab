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

# Windows boxes are never published: everyone builds their own with
# tools/packer. build.sh adds them as local/<name>; solo2121/<name> works too.
# See docs/guides/windows-boxes.md.
OWN_WINDOWS_BOXES = %w[windows-server-2022 windows-10 windows-11].freeze

# Which workstations the AD labs run: LAB_WINDOWS=10 (default), 11 or both.
LAB_WINDOWS = ENV.fetch('LAB_WINDOWS', '10').downcase
unless %w[10 11 both].include?(LAB_WINDOWS)
  raise "Invalid LAB_WINDOWS '#{LAB_WINDOWS}'. Use 10, 11 or both."
end

# A profile lists the Windows 10 workstation. Swap in the one(s) asked for.
def workstations(vms, win10:, win11:)
  chosen = { '10' => [win10], '11' => [win11], 'both' => [win10, win11] }.fetch(LAB_WINDOWS)
  vms.flat_map { |vm| vm == win10 ? chosen : [vm] }
end

def libvirt_box_added?(box)
  home = ENV.fetch('VAGRANT_HOME', File.join(Dir.home, '.vagrant.d'))
  # A VirtualBox copy of the same name is no use to libvirt.
  Dir.glob('**/libvirt/metadata.json', base: File.join(home, 'boxes', box.sub('/', '-VAGRANTSLASH-'))).any?
end

# The name of your Windows box. If none is added yet, the local/ name.
def own_windows_box(name)
  ["local/#{name}", "solo2121/#{name}"].find { |box| libvirt_box_added?(box) } || "local/#{name}"
end

if ENV['LAB_BOXES'] == 'solo2121'
  OWN_LINUX_BOXES.each { |var, name| ENV[var] ||= "solo2121/#{name}" }
  # The default Kali version pin does not exist for our own box.
  ENV['KALI_BOX_VERSION'] ||= '>= 0' if ENV['KALI_BOX'] == 'solo2121/kali-rolling'
end

# Tell Vagrant where to find one of our boxes. Linux boxes come from the
# catalogs. A Windows box that isn't added yet is taken from the place build.sh
# leaves it, so if you haven't built it, the error names tools/packer.
def set_own_box_url(vm)
  owner, name = vm.vm.box.to_s.split('/', 2)
  if owner == 'solo2121' && OWN_LINUX_BOXES.value?(name)
    vm.vm.box_url = "#{OWN_BOX_CATALOG}/#{name}.json"
  elsif owner == 'local' && OWN_WINDOWS_BOXES.include?(name) && !libvirt_box_added?(vm.vm.box)
    built = File.expand_path("../tools/packer/#{name}/output/#{name}-libvirt.box", __dir__)
    vm.vm.box_url = "file://#{built.gsub('%', '%25').gsub(' ', '%20')}"
  end
end
