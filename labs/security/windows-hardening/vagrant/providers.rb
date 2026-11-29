# Provider helpers
# Private network, libvirt and VirtualBox settings.
# Loaded in order by the Vagrantfile (require_relative); see vagrant/README.md.

def configure_network(vm, ip)
  if PROVIDER == :libvirt
    vm.vm.network :private_network,
      ip: ip,
      libvirt__network_name: LAB_NET,
      libvirt__forward_mode: "none",
      libvirt__dhcp_enabled: false,
      libvirt__driver_name: "qemu",
      auto_config: false
  else
    vm.vm.network "private_network", ip: ip, virtualbox__intnet: "winhardening_lab"
  end
end

def configure_libvirt(vm, overrides = {})
  settings = DEFAULT_CONFIG.merge(overrides)
  vm.vm.provider :libvirt do |libvirt|
    libvirt.memory = settings[:memory]
    libvirt.cpus = settings[:cpus]
    libvirt.disk_bus = settings[:disk_bus]
    libvirt.nic_model_type = settings[:nic_model_type]
    libvirt.video_type = settings[:video_type]
    libvirt.video_vram = settings[:video_vram]
    libvirt.default_prefix = ""
    libvirt.nested = true
    libvirt.graphics_type = "vnc"
    libvirt.graphics_ip = "127.0.0.1"
    libvirt.video_accel3d = false
    libvirt.qemu_use_session = false
    libvirt.uri = 'qemu:///system'
    libvirt.mgmt_attach = true

    if settings[:guest] == :windows
      libvirt.cpu_mode = "host-passthrough"
      libvirt.cpu_model = "host"
      if libvirt.respond_to?(:channel)
        begin
          libvirt.channel type: "unix", target_name: "org.qemu.guest_agent.0", target_type: "virtio"
        rescue => e
          puts "[WARN] Failed to configure guest agent channel: #{e.message}"
        end
      end
    end

    if settings[:disk_size]
      libvirt.storage :file, size: "#{settings[:disk_size]}G", type: "qcow2", bus: "virtio"
    end
  end
end

def configure_virtualbox(vm, overrides = {})
  settings = DEFAULT_CONFIG.merge(overrides)
  vm.vm.provider :virtualbox do |vb|
    vb.memory = settings[:memory]
    vb.cpus = settings[:cpus]
    vb.gui = LAB_GUI
    vb.linked_clone = true
    vb.customize ["modifyvm", :id, "--hwvirtex", "on"]
    vb.customize ["modifyvm", :id, "--nestedpaging", "on"]
    if settings[:guest] == :windows
      vb.customize ["modifyvm", :id, "--vram", "128"]
      vb.customize ["modifyvm", :id, "--graphicscontroller", "vboxsvga"]
      vb.customize ["modifyvm", :id, "--audio", "none"]
    end
    vb.customize ["modifyvm", :id, "--ioapic", "on"]
    vb.customize ["modifyvm", :id, "--rtcuseutc", "on"]
    vb.customize ["modifyvm", :id, "--nic1", "nat"]
    vb.customize ["modifyvm", :id, "--nic2", "hostonly"]
  end
end

def configure_provider(vm, overrides = {})
  PROVIDER == :libvirt ? configure_libvirt(vm, overrides) : configure_virtualbox(vm, overrides)
end
