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
```

`build.sh` adds each box to Vagrant as `local/<name>`. Check with:

```bash
vagrant box list | grep windows
```

The Windows 10 template needs an LTSC ISO, and Microsoft no longer offers a
public evaluation download of it. Without one, leave `win10` out, or point
`WIN10_BOX` at a box you have the right to use.

## Start the lab

Run the lab as usual, with `vagrant up` or `scripts/vagrant_manager.py`. There is
nothing to set.

If a box is missing, Vagrant stops with an error that names a file under
`tools/packer/`. Build that box and try again.

A VM that already exists keeps the disk it was created from. To move it to your
box, destroy it and create it again. This erases the VM, and the domain
controller takes the whole domain with it, so destroy the Windows VMs together.

## Using a different box

`WIN2022_BOX`, `WIN2019_BOX` and `WIN10_BOX` override the names:

```bash
WIN10_BOX=my/windows-10 vagrant up win10
```

On VirtualBox there's no template yet. Server 2022 machines default to
`gusztavvargadr/windows-server-2022-standard`, which I haven't tested with these
labs, and `win10` needs a box you supply.
