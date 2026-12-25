# Building the lab's boxes

These Packer templates make small base boxes. The lab installs its own software
when it starts the machines, so there's no need to bake it into the box.

I've built these on an Ubuntu host with libvirt: Ubuntu 24.04, Rocky 10,
AlmaLinux 10, Kali, OPNsense, Windows 10 and Server 2022. The Windows 11
template and the VirtualBox builds haven't been tried yet.

The labs can run Windows 10, Windows 11 or both (`LAB_WINDOWS`). See
[Windows boxes](../../docs/guides/windows-boxes.md).

## What you need

- Packer, QEMU/KVM and Vagrant with the libvirt plugin
- `xorriso` (for the Windows drivers)
- About 8 GB of free RAM and 50 GB of free disk

## Build a box

```bash
cd tools/packer
./build.sh ubuntu-2404
```

The script builds the box, adds it to Vagrant as `local/ubuntu-2404`, starts it,
reboots it and logs in. If all of that works you'll see `PASSED`.

Other names: `rocky-10`, `almalinux-10`, `kali-rolling`. `./build.sh all` builds
the Linux ones in a row. A box that's already built is skipped, so delete its
`output` folder to build it again.

Packer downloads the Linux ISOs for you. Point releases change over time, so if a
download returns 404, update `iso_url` and `iso_checksum` in the template.

## OPNsense

Download the amd64 **nano** image from opnsense.org first:

```bash
OPNSENSE=~/iso/OPNsense-26.7-nano-amd64.img.bz2 ./build.sh opnsense
```

Packer types the setup commands on the console. If it gets stuck, watch it with
`packer build -var headless=false -var image=$PWD/image.img .` inside `opnsense/`.

## Windows

Get the evaluation ISO from Microsoft, plus `virtio-win.iso` for the drivers:

```bash
ISO=~/iso/server2022.iso VIRTIO=~/iso/virtio-win.iso ./build.sh windows-server-2022
```

`windows-10` (needs an LTSC ISO) and `windows-11` work the same way. Windows 11
normally wants a TPM and Secure Boot, and this template skips those checks.
Microsoft doesn't support that, so use it for lab work only.

Packaging a Windows box needs a lot of temporary space. The script uses
`~/.cache/packer-tmp` for it instead of `/tmp`.

## Using your builds in the lab

The labs use your Windows boxes on their own, as soon as `build.sh` has added
them. See [Windows boxes](../../docs/guides/windows-boxes.md).

For the Linux boxes you built:

```bash
source tools/packer/use-local-boxes.sh
vagrant up <machine>
```

Run the `source` line with the right path for where you are. It points the lab at
the boxes you've built and leaves the rest alone.

To download my published boxes instead, see
[using my own boxes](../../docs/guides/own-boxes.md).

## Please note

- Every box uses well-known passwords. Keep them on an isolated lab network.
- Don't share the Windows boxes. They contain Microsoft evaluation software.
