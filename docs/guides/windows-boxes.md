# Windows boxes

The labs don't download any Windows box. You build your own with the templates
in [`tools/packer`](../../tools/packer/README.md), and the labs use them. I can't
share mine, because they contain Microsoft evaluation software.

This covers the Active Directory lab, the segmented (VLAN) lab and the Windows
hardening lab, on **libvirt**.

## What to build

| Box | Machines |
|---|---|
| `windows-server-2022` | `dc01`, `db01`, `ca01-esc`, `print01`, and the hardening lab |
| `windows-10` | `win10` |
| `windows-11` | `win11` |

You need Server 2022, and at least one of Windows 10 or 11.

In the segmented lab, `DB01` and `print01` used to run Server 2019. They now use
the Server 2022 box.

## Build them

1. Download the evaluation ISOs from Microsoft, and `virtio-win.iso` for the
   drivers.
2. From your copy of the repository:

```bash
cd tools/packer
ISO=~/iso/server2022.iso VIRTIO=~/iso/virtio-win.iso ./build.sh windows-server-2022
ISO=~/iso/windows10.iso VIRTIO=~/iso/virtio-win.iso ./build.sh windows-10
ISO=~/iso/windows11.iso VIRTIO=~/iso/virtio-win.iso ./build.sh windows-11
```

`build.sh` adds each box to Vagrant as `local/<name>`. Check with:

```bash
vagrant box list | grep windows
```

The Windows 10 template needs an LTSC ISO, and Microsoft no longer offers a
public evaluation download of it. If you don't have one, use Windows 11: the
[Windows 11 Enterprise evaluation](https://www.microsoft.com/en-us/evalcenter/evaluate-windows-11-enterprise)
is still available.

## Windows 10, Windows 11, or both

Set `LAB_WINDOWS` to pick the workstation in the Active Directory lab and the
segmented lab:

| `LAB_WINDOWS` | Workstations | Extra guest RAM |
|---|---|---|
| `10` (default) | `win10` | none |
| `11` | `win11` | 2 GB more than `win10` |
| `both` | `win10` and `win11` | 4 GB |

```bash
LAB_WINDOWS=11 vagrant up
LAB_WINDOWS=both python3 scripts/vagrant_manager.py
```

To keep your choice, add `export LAB_WINDOWS=11` to your shell profile. Use the
same value for every command, or Vagrant won't find the machine.

| Machine | Base lab IP | Segmented lab IP | RAM |
|---|---|---|---|
| `win10` | 172.28.128.30 | 172.28.20.30 | 2 GB |
| `win11` | 172.28.128.31 | 172.28.20.31 | 4 GB |

Things to know about Windows 11:

- It asks for SMB signing by default, so SMB relay exercises that work against
  Windows 10 can fail against it.
- The walkthroughs and the attack automation script are written for `win10`. With
  Windows 11, use its IP address and name instead.
- The template skips the TPM and Secure Boot checks. Microsoft doesn't support
  that, so keep it to lab work.
- I haven't built this template or run the lab with it yet.

## Start the lab

Run the lab as usual, with `vagrant up` or `scripts/vagrant_manager.py`. There is
nothing to set unless you want Windows 11.

If a box is missing, Vagrant stops with an error that names a file under
`tools/packer/`. Build that box and try again.

A VM that already exists keeps the disk it was created from. To move it to your
box, destroy it and create it again. This erases the VM, and the domain
controller takes the whole domain with it, so destroy the Windows VMs together.

## Using a different box

`WIN2022_BOX`, `WIN2019_BOX`, `WIN10_BOX` and `WIN11_BOX` override the names:

```bash
WIN10_BOX=my/windows-10 vagrant up win10
```

On VirtualBox there's no template yet. Server 2022 machines default to
`gusztavvargadr/windows-server-2022-standard`, which I haven't tested with these
labs, and `win10` or `win11` needs a box you supply.
