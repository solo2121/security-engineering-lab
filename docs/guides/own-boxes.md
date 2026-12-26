# Using my own boxes

I build the lab's base boxes myself with the Packer templates in
[`tools/packer`](../../tools/packer/README.md), so the lab doesn't have to depend
on boxes someone else might remove. They work with **libvirt** only.

> These boxes have well-known passwords (`vagrant`/`vagrant`, and
> `root`/`opnsense` on the router). Keep them on an isolated lab network.

## The boxes

On libvirt every lab uses them by default. There is nothing to set.

| Box | What it is | How you get it | VirtualBox uses |
|---|---|---|---|
| `solo2121/ubuntu-2404` | Ubuntu 24.04 | GitHub release | `bento/ubuntu-24.04` |
| `solo2121/rocky-10` | Rocky Linux 10 | GitHub release | the official Rocky 10 image |
| `solo2121/almalinux-10` | AlmaLinux 10 | GitHub release | `almalinux/10` |
| `solo2121/kali-rolling` | Kali Rolling, no desktop | GitHub release | `kalilinux/rolling` |
| `solo2121/opnsense` | OPNsense | GitHub release | `harmonnine/opnsense` |
| `solo2121/windows-11` | Windows 11 | [you build it](windows-boxes.md) | a box you supply |
| `solo2121/windows-server-2022` | Windows Server 2022 | [you build it](windows-boxes.md) | `gusztavvargadr/windows-server-2022-standard` |

The first `vagrant up` downloads a box. After that Vagrant uses the copy it has.

`linux01`, `llm01`, `cloud-pentest` and `juice-shop` use `solo2121/ubuntu-2404` too.

## Using another box

Each box has a variable: `UBUNTU2404_BOX`, `ROCKY_BOX`, `ALMA_BOX`, `KALI_BOX`,
`OPNSENSE_BOX`, `WIN11_BOX` and `WIN2022_BOX`.

```bash
KALI_BOX=kalilinux/rolling vagrant up kali
```

If a VM already exists, it keeps its old box. Run `vagrant destroy <name>` first
if you want it rebuilt, and remember that this erases the VM.

## After December 31, 2026

HashiCorp closes its box service that day.

**On libvirt nothing changes.** Every lab uses a `solo2121/` box: the Linux ones come
from GitHub and you build the Windows ones.

**On VirtualBox**, a box you have already added keeps working.

| Box | What to do |
|---|---|
| `almalinux/10` | Nothing. The lab gets it from AlmaLinux's own catalog |
| Rocky Linux 10 | Nothing. It downloads from rockylinux.org |
| `bento/ubuntu-24.04`, `kalilinux/rolling`, `harmonnine/opnsense` | Add them before the date. I haven't found a new home for them |
| `gusztavvargadr/windows-server-2022-standard` | Add it before the date. Its author is moving to `VAGRANT_SERVER_URL=https://vagrant.gusztavvargadr.me`, which I haven't tried |

```bash
vagrant box add bento/ubuntu-24.04 --provider virtualbox
vagrant box add kalilinux/rolling --box-version 2026.1.0 --provider virtualbox
vagrant box add harmonnine/opnsense --provider virtualbox
vagrant box add gusztavvargadr/windows-server-2022-standard --provider virtualbox
```

## Using your own catalogs

The labs read the box catalogs from `boxes/` in your copy of the repository.
To pin an older set, or to host boxes yourself, point `LAB_BOX_CATALOG` at
another folder of catalogs:

```bash
LAB_BOX_CATALOG=file:///path/to/boxes vagrant up
```

Publishing new builds is covered in the
[Packer notes](../../tools/packer/README.md#publishing-new-builds).
