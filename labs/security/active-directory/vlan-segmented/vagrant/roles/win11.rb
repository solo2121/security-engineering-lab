# WIN11 provisioning
# VM-specific provisioners for WIN11.
# Loaded in order by the Vagrantfile (require_relative); see vagrant/README.md.

def provision_win11(vm)
  vm.vm.provision "shell", name: "win11-config", privileged: true, run: "once", inline: render_provision("win11/win11-config.ps1")

  disable_internet_gateway(vm, "win11")
end
