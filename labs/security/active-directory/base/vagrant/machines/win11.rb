# VM definition: win11
# Loaded by the Vagrantfile, which calls define_win11(config).

def define_win11(config)
  # ===========================================================================
  # WIN11 (LAB_WINDOWS=11 or both)
  # ===========================================================================
  config.vm.define "win11" do |vm|
    vm.vm.box = WIN11_BOX
    set_own_box_url(vm)
    vm.vm.hostname = "win11"
    vm.vm.synced_folder ".", "/vagrant", disabled: true
    # Use default timeouts for non-DC VMs
    configure_windows_comm(vm, "vagrant", "vagrant")

    # Windows 11 needs 4 GB of RAM, and the box disk is 64 GB.
    domain_join_windows(vm, "WIN11", VM_IPS[:win11], VM_MEMORY[:win11], 64)

    vm.vm.provision "shell", name: "win11-config", privileged: true, inline: render_provision("win11/win11-config.ps1")

    disable_internet_gateway(vm, "win11")
    add_health_check(vm, "win11")
  end
end
