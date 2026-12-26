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

`linux01`, `llm01`, `cloud-pentest` and `juice-shop` still run Ubuntu 22.04 from
`generic/ubuntu2204`; I don't build that one.

## Using another box

Each box has a variable: `UBUNTU2404_BOX`, `ROCKY_BOX`, `ALMA_BOX`, `KALI_BOX`,
`OPNSENSE_BOX`, `WIN11_BOX` and `WIN2022_BOX`.

```bash
KALI_BOX=kalilinux/rolling vagrant up kali
```

If a VM already exists, it keeps its old box. Run `vagrant destroy <name>` first
if you want it rebuilt, and remember that this erases the VM.

## Publishing new builds

These are my notes for releasing the boxes.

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

After rebuilding boxes, use a new version number, for example
`VERSION=1.1.0 ./publish.sh`. The script won't replace a released box with a
different one unless you add `FORCE=1`.

To get a Windows box back from MEGA:

```bash
./get-windows-box.sh windows-server-2022   # adds solo2121/windows-server-2022
```
