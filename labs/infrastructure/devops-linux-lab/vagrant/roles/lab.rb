# Role: lab
# provision_lab adds this role's ports and provisioners.
# Loaded in order by the Vagrantfile (require_relative); see vagrant/README.md.

# A stock system for exam practice: no shared folder, no guest additions updates
# and no packages except bash-completion. Only the other practice VMs are added
# to /etc/hosts, once.
def configure_clean_practice_vm(vm)
  vm.vm.synced_folder ".", "/vagrant", disabled: true
  vm.vbguest.auto_update = false if PROVIDER == :virtualbox && Vagrant.has_plugin?("vagrant-vbguest")
  vm.vm.provision "shell", inline: render_provision("common/lab-hosts.sh", HOSTS_ENTRIES: LINUX_HOSTS_ENTRIES)
  vm.vm.provision "shell", name: "bash-completion", inline: render_provision("common/bash-completion.sh")
end

def provision_lab(vm)
  vm.vm.provision "shell", inline: render_provision("ansible/lab-ssh-setup.sh")
end
