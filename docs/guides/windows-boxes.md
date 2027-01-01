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
| `windows-11` | `win11` |

## Build them

1. Download the evaluation ISOs from Microsoft:
   [Windows Server 2022](https://www.microsoft.com/en-us/evalcenter/evaluate-windows-server-2022)
   and [Windows 11 Enterprise](https://www.microsoft.com/en-us/evalcenter/evaluate-windows-11-enterprise).
   You also need the drivers for the Windows build: the
   [VirtIO ISO from the Fedora project](https://fedorapeople.org/groups/virt/virtio-win/direct-downloads/stable-virtio/virtio-win.iso).
2. From your copy of the repository:

```bash
cd tools/packer
ISO=~/iso/server2022.iso VIRTIO=~/iso/virtio-win.iso ./build.sh windows-server-2022
ISO=~/iso/windows11.iso VIRTIO=~/iso/virtio-win.iso ./build.sh windows-11
```

`build.sh` adds each box to Vagrant as `solo2121/<name>`. Check with:

```bash
vagrant box list | grep windows
```

## Start the lab

Run the lab as usual, with `vagrant up` or `scripts/vagrant_manager.py`. There is
nothing to set.

If a box is missing, `vagrant up` stops for that VM and shows where to download
the ISO and which `build.sh` command to run. Other commands, and VMs you already
created, work as before.

A VM that already exists keeps the disk it was created from. To move it to your
box, destroy it and create it again. This erases the VM, and the domain
controller takes the whole domain with it, so destroy the Windows VMs together.

## Windows 11 in the lab

The workstation is `win11`, with 4 GB of RAM. Its IP address is `172.28.128.30`,
or `172.28.20.30` in the segmented lab.

- Windows 11 asks for SMB signing by default, so SMB relay against it can fail.
- EternalBlue doesn't work against it.
- The template skips the TPM and Secure Boot checks. Microsoft doesn't support
  that, so keep it to lab work.

## Using a different box

`WIN2022_BOX`, `WIN2019_BOX` and `WIN11_BOX` override the names:

```bash
WIN11_BOX=my/windows-11 vagrant up win11
```

On VirtualBox there's no template yet. Server 2022 machines default to
`gusztavvargadr/windows-server-2022-standard`, which I haven't tested with these
labs, and `win11` needs a box you supply.
