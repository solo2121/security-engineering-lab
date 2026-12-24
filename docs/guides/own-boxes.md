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
| `solo2121/windows-server-2022` | the Server 2022 evaluation box | you build it |
| `solo2121/windows-10` | the Windows 10 evaluation box | you build it |

Some machines still use other people's boxes: the Ubuntu 22.04, openSUSE,
Server 2019 and Metasploitable2 ones.

## Windows

I don't share Windows boxes, because Microsoft's evaluation software isn't mine
to give away. Build your own with the template, then add it under the name the
lab looks for:

```bash
cd tools/packer
vagrant box add --name solo2121/windows-server-2022 \
  windows-server-2022/output/windows-server-2022-libvirt.box
```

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
