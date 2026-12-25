# Using my own boxes

I build the lab's base boxes myself with the Packer templates in
[`tools/packer`](../../tools/packer/README.md), so the lab doesn't have to depend
on boxes someone else might remove. They work with **libvirt** only.

> These boxes have well-known passwords (`vagrant`/`vagrant`, and
> `root`/`opnsense` on the router). Keep them on an isolated lab network.

## How to use them

Add `LAB_BOXES=solo2121` in front of your Vagrant command:

```bash
LAB_BOXES=solo2121 vagrant up kali
```

The first time, Vagrant downloads the box. After that it uses the copy it already
has. Without `LAB_BOXES`, the lab works as it always did.

If a VM already exists, it keeps its old box. Run `vagrant destroy <name>` first
if you want it rebuilt, and remember that this erases the VM.

| Box | Used instead of | Where it comes from |
|---|---|---|
| `solo2121/ubuntu-2404` | `bento/ubuntu-24.04` | GitHub release |
| `solo2121/rocky-10` | the official Rocky 10 image | GitHub release |
| `solo2121/almalinux-10` | `almalinux/10` | GitHub release |
| `solo2121/kali-rolling` | `kalilinux/rolling` | GitHub release |
| `solo2121/opnsense` | `harmonnine/opnsense-kvm` | GitHub release |

Some machines still use other people's boxes: the Ubuntu 22.04 and openSUSE
ones.

## Windows

The labs use the Windows boxes you build, with or without `LAB_BOXES`. See
[Windows boxes](windows-boxes.md).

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
./get-windows-box.sh windows-server-2022
```
