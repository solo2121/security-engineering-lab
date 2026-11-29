# Lab code (`vagrant/`)

The [`Vagrantfile`](../Vagrantfile) keeps the banner, a list of `require_relative`
lines and the `Vagrant.configure` block. The rest of the code lives here, loaded in the
order below. The order matters, because a file may use constants defined by the files
before it, and some files run steps when they load (provider message, profile banner,
input checks).

| File | What it holds |
|---|---|
| `provider.rb` | `PROVIDER` (from `--provider`, `VAGRANT_DEFAULT_PROVIDER` or the host OS) and `LAB_GUI` |
| `domain.rb` | `DOMAIN_NAME`, `DOMAIN_NETBIOS`, `LAB_SUBNET`, `LAB_NET` |
| `vm_settings.rb` | loads `provision/advanced/vagrant_advanced.rb`, then `VM_IPS`, `VM_MEMORY`, `VM_CPUS` |
| `profiles.rb` | `LAB_PROFILES`, the validated `LAB_PROFILE`, `profile_includes?` and the profile banner |
| `settings.rb` | default passwords, `ADVANCED_SETTINGS`, libvirt and WinRM environment, Vagrant version and input checks |
| `defaults.rb` | `DEFAULT_CONFIG`, `WINDOWS_CONFIG` |
| `providers.rb` | private network, libvirt and VirtualBox settings |
| `windows.rb` | WinRM communicator and the static-IP provisioner |
| `machines/dc01-hardened.rb` | `define_dc01_hardened`: AD promotion, the hardening baseline, optional advanced controls |
| `machines/win-member.rb` | `define_win_member`: domain join and member baseline (`LAB_PROFILE=full` only) |

## Changing the lab

- **The hardening baseline:** edit the `phase4-hardening-baseline` provisioner in `machines/dc01-hardened.rb`
  and update `docs/hardening-guide.md` in the same commit.
- **A VM's IP, memory or CPUs:** edit `vm_settings.rb` (or set the matching environment variable).
- **Add a profile or VM:** add it to `profiles.rb`, add a `machines/<vm>.rb` with a `define_<vm>` function,
  a `require_relative` line and a call in the Vagrantfile.

The PowerShell inside the `<<-SHELL` blocks is sent to the guests exactly as written, including its
indentation, so keep the indentation of those blocks when you edit them.

`tests/python/test_hardening_lab_vagrant_layout.py` fails if a file here is not loaded.
