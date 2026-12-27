# Lab and repository workflows

Longer procedures for working on the labs. For the everyday `vagrant` commands, see [Common workflows](common-workflows.md).

---

## Table of Contents

- [Lab Lifecycle](#lab-lifecycle)
- [Development Workflows](#development-workflows)
- [Troubleshooting Workflows](#troubleshooting-workflows)
- [Operational Workflows](#operational-workflows)
- [Security Workflows](#security-workflows)

---

## Lab Lifecycle

Run these from the lab you want:

| Lab | Folder |
|---|---|
| Active Directory | `labs/security/active-directory/base` |
| Segmented Active Directory | `labs/security/active-directory/vlan-segmented` |
| DevOps/DevSecOps | `labs/infrastructure/devops-linux-lab` |
| Windows Server Hardening | `labs/security/windows-hardening` |

```bash
vagrant validate     # check the configuration
vagrant status       # see which VMs exist
vagrant up           # start the VMs in the current profile
vagrant halt         # shut them down and keep their disks
vagrant destroy      # delete them, and their data
```

The first `vagrant up` downloads the Linux boxes. Build the Windows boxes before you start: see [Windows boxes](../windows-boxes.md). VM names differ between labs, so check `vagrant status` or the lab's README.

---

## Development Workflows

### Testing the Ansible playbooks

```bash
cd labs/infrastructure/devops-linux-lab/ansible
cp inventory/hosts.example.ini inventory/hosts.ini   # then check the addresses

ansible-playbook -i inventory/hosts.ini site.yml --syntax-check
ansible-playbook -i inventory/hosts.ini site.yml --check
ansible-playbook -i inventory/hosts.ini site.yml -v
```

### Debugging provisioning

```bash
VAGRANT_LOG=debug vagrant up > vagrant.log 2>&1
vagrant provision <vm-name>
```

The provisioning scripts are in each lab's `provision/` directory.

---

## Troubleshooting Workflows

### A lab won't start

```bash
vagrant status
virsh -c qemu:///system list --all
systemctl status libvirtd
free -h
df -h ~ /var/lib/libvirt/images
```

Then see [Troubleshooting](../../setup/troubleshooting.md).

### Network problems

```bash
vagrant ssh <vm-name> -c 'ip addr; ip route'
virsh -c qemu:///system net-list --all
```

The lab networks are isolated on purpose, so check the lab's README before treating "no route" as a fault.

### SSH problems

```bash
vagrant ssh-config <vm-name>
vagrant reload <vm-name>
```

---

## Operational Workflows

### Snapshots

```bash
vagrant snapshot save <vm-name> before-testing
vagrant snapshot list <vm-name>
vagrant snapshot restore <vm-name> before-testing
vagrant snapshot delete <vm-name> before-testing
```

More options are in [Lab Reset and Cleanup](lab-reset-and-cleanup.md).

### Watching resources

```bash
free -h
df -h /var/lib/libvirt/images
virsh -c qemu:///system list
virsh -c qemu:///system dominfo <domain-name>
```

### Backing up your changes

The repository holds the lab configuration, so commit your changes to your own branch or fork. VM disks are large and can be rebuilt. Back up only the data you made inside a VM, and your box files.

---

## Security Workflows

Run exercises only inside the isolated lab. See the [Security Scope](../../security-scope.md).

- **Active Directory:** start `kali` and `dc01`, then follow the [attack guide](../../../labs/security/active-directory/base/docs/attack-guide.md). It has the accounts, addresses and commands.
- **Network segmentation:** follow the [segmented lab README](../../../labs/security/active-directory/vlan-segmented/README.md) and its [networking notes](../../../labs/security/active-directory/vlan-segmented/docs/networking.md).
- **LLM security:** follow the [LLM lab guide](../../../labs/security/active-directory/base/llm-lab/README.md).

---

## CI/CD Integration Workflows

```bash
python3 -m pip install -r requirements-dev.txt
pre-commit install
pre-commit run --all-files

make lint format test security docs-refs
make validate        # needs Vagrant
```

See [CONTRIBUTING.md](../../../CONTRIBUTING.md) before opening a pull request.

---

## Cleanup Workflows

```bash
du -sh /var/lib/libvirt/images ~/.vagrant.d
vagrant destroy          # in each lab folder you no longer need
vagrant box list
vagrant box prune        # removes old box versions
vagrant global-status --prune
```

To remove one box: `vagrant box remove <box-name>`. You will have to download or build it again.
