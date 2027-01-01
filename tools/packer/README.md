# Building the lab's boxes

These Packer templates make small base boxes. The lab installs its own software
when it starts the machines, so there's no need to bake it into the box.

I've built these on an Ubuntu host with libvirt: Ubuntu 24.04, Rocky 10,
AlmaLinux 10, Kali, OPNsense, Server 2022 and Windows 11. The VirtualBox builds
haven't been tried yet.

## What you need

- Packer, QEMU/KVM and Vagrant with the libvirt plugin
- `xorriso` (for the Windows drivers)
- About 8 GB of free RAM and 50 GB of free disk

## Build a box

```bash
cd tools/packer
./build.sh ubuntu-2404
```

The script builds the box, adds it to Vagrant as `solo2121/ubuntu-2404`, starts it,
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

Get the evaluation ISO from Microsoft, plus the drivers for the Windows build: the
[VirtIO ISO from the Fedora project](https://fedorapeople.org/groups/virt/virtio-win/direct-downloads/stable-virtio/virtio-win.iso).

```bash
ISO=~/iso/server2022.iso VIRTIO=~/iso/virtio-win.iso ./build.sh windows-server-2022
```

`windows-11` works the same way. Windows 11
normally wants a TPM and Secure Boot, and this template skips those checks.
Microsoft doesn't support that, so use it for lab work only.

Packaging a Windows box needs a lot of temporary space. The script uses
`~/.cache/packer-tmp` for it instead of `/tmp`.

## Using your builds in the lab

`build.sh` adds each box under the name the labs look for, so there is nothing
to set. If you also downloaded a release of the same box, Vagrant picks the
release because its version is higher. Remove it to use your build:

```bash
vagrant box remove solo2121/rocky-10 --box-version 1.0.0
```

See [using my own boxes](../../docs/guides/own-boxes.md).

## Publishing new builds

These are my notes for releasing the boxes. You don't need them to use the lab.

```bash
sudo apt install -y gh    # get rclone from rclone.org; older distro builds crash with MEGA
gh auth login
rclone config     # new remote called "mega", type "mega"
cd tools/packer
BUILD_DIR=/path/to/your/built/packer ./publish.sh
git add ../../boxes ../../scripts/box_manifest.json
git commit -m "Update box catalogs"
git push
```

The script publishes the boxes it finds and skips the rest. After a rebuild, use
a new version, for example `VERSION=1.1.0 ./publish.sh`. It won't replace a
released box with a different one unless you add `FORCE=1`.

To get a Windows box back from MEGA:

```bash
./get-windows-box.sh windows-server-2022   # adds solo2121/windows-server-2022
```

## Please note

- Every box uses well-known passwords. Keep them on an isolated lab network.
- Don't share the Windows boxes. They contain Microsoft evaluation software.
