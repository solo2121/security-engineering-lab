#!/usr/bin/env bash
# QEMU guest agent for libvirt, Guest Additions for VirtualBox.
set -euxo pipefail
export DEBIAN_FRONTEND=noninteractive

if [ "${BUILDER:-}" = "virtualbox-iso" ]; then
  if command -v apt-get >/dev/null; then
    apt-get update
    apt-get install -y build-essential dkms bzip2 "linux-headers-$(uname -r)"
  else
    dnf install -y gcc make perl bzip2 tar elfutils-libelf-devel "kernel-devel-$(uname -r)"
  fi
  iso=/home/vagrant/VBoxGuestAdditions.iso
  mkdir -p /mnt/vbox
  mount -o loop,ro "$iso" /mnt/vbox
  # The installer can exit non-zero even when it worked, so check the result.
  sh /mnt/vbox/VBoxLinuxAdditions.run --nox11 || true
  umount /mnt/vbox
  rm -f "$iso"
  command -v VBoxService >/dev/null || { echo "Guest Additions did not install" >&2; exit 1; }
else
  if command -v apt-get >/dev/null; then
    apt-get update
    apt-get install -y qemu-guest-agent
  else
    dnf install -y qemu-guest-agent
  fi
fi

# git is not on the minimal ISO, so install it from the online repos.
if command -v dnf >/dev/null; then dnf install -y git; fi
