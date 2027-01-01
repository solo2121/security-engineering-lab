# The lab's own boxes, all named solo2121/<name>. See docs/guides/own-boxes.md.
#
# Linux boxes are public: Vagrant downloads them on the first "vagrant up".
# The catalogs are read from your copy of the repository. Vagrant only treats a
# web address as a catalog when the server calls it JSON, and
# raw.githubusercontent.com serves plain text. "git pull" gets new versions.
OWN_BOX_CATALOG = ENV.fetch('LAB_BOX_CATALOG') do
  "file://#{File.expand_path('../boxes', __dir__).gsub('%', '%25').gsub(' ', '%20')}"
end

OWN_LINUX_BOXES = %w[ubuntu-2404 rocky-10 almalinux-10 kali-rolling opnsense].freeze

# Windows boxes are never published: everyone builds their own with
# tools/packer. See docs/guides/windows-boxes.md.
OWN_WINDOWS_BOXES = %w[windows-server-2022 windows-11].freeze

# Our boxes are built for libvirt only, so VirtualBox gets a public box.
def own_box(name, virtualbox_box)
  PROVIDER == :virtualbox ? virtualbox_box : "solo2121/#{name}"
end

def libvirt_box_added?(box)
  home = ENV.fetch('VAGRANT_HOME', File.join(Dir.home, '.vagrant.d'))
  # A VirtualBox copy of the same name is no use to libvirt.
  Dir.glob('**/libvirt/metadata.json', base: File.join(home, 'boxes', box.sub('/', '-VAGRANTSLASH-'))).any?
end

WINDOWS_ISO_PAGES = {
  'windows-server-2022' => 'https://www.microsoft.com/en-us/evalcenter/evaluate-windows-server-2022',
  'windows-11' => 'https://www.microsoft.com/en-us/evalcenter/evaluate-windows-11-enterprise'
}.freeze

def missing_windows_box_message(name)
  <<~MESSAGE
    The box solo2121/#{name} isn't on this computer.
    Windows boxes aren't published, so you build it once yourself.

    1. Download the evaluation ISO:
       #{WINDOWS_ISO_PAGES.fetch(name)}
       You also need virtio-win.iso for the drivers:
       https://fedorapeople.org/groups/virt/virtio-win/direct-downloads/stable-virtio/virtio-win.iso
    2. Build the box (change the two paths to your files):

       cd "#{File.expand_path('../tools/packer', __dir__)}"
       ISO=~/iso/#{name}.iso VIRTIO=~/iso/virtio-win.iso ./build.sh #{name}

    Already have the .box file? Add it instead:

       vagrant box add --name solo2121/#{name} /path/to/#{name}-libvirt.box

    Then run your command again. Guide: docs/guides/windows-boxes.md
  MESSAGE
end

# Stop "vagrant up" with instructions before Vagrant tries to fetch a box that
# nobody publishes. Other commands, and VMs that already exist, aren't affected.
def explain_missing_windows_box(vm, name)
  vm.trigger.before :up do |trigger|
    trigger.ruby do |_env, machine|
      next unless machine.state.id == :not_created

      text = missing_windows_box_message(name)
      error = Class.new(Vagrant::Errors::VagrantError) { define_method(:error_message) { text } }
      raise error
    end
  end
end

# Tell Vagrant where to find one of our boxes. Linux boxes come from the
# catalogs. A Windows box that isn't added yet is taken from the place build.sh
# leaves it. If it isn't there either, "vagrant up" says how to build it.
def set_own_box_url(vm)
  owner, name = vm.vm.box.to_s.split('/', 2)
  return unless owner == 'solo2121'

  if OWN_LINUX_BOXES.include?(name)
    vm.vm.box_url = "#{OWN_BOX_CATALOG}/#{name}.json"
  elsif OWN_WINDOWS_BOXES.include?(name) && !libvirt_box_added?(vm.vm.box)
    built = File.expand_path("../tools/packer/#{name}/output/#{name}-libvirt.box", __dir__)
    if File.file?(built)
      vm.vm.box_url = "file://#{built.gsub('%', '%25').gsub(' ', '%20')}"
    else
      explain_missing_windows_box(vm, name)
    end
  end
end
