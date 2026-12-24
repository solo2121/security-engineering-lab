#!/usr/bin/env bash
set -euxo pipefail

if command -v apt-get >/dev/null; then
  apt-get clean
  rm -rf /var/lib/apt/lists/*
else
  dnf clean all
fi

find /var/log -type f -exec truncate -s 0 {} +
truncate -s 0 /etc/machine-id
# The minimal Rocky and Alma installs have no /var/lib/dbus.
mkdir -p /var/lib/dbus
ln -sfn /etc/machine-id /var/lib/dbus/machine-id

# Zero free space so the box compresses well. dd stops when the disk is full.
dd if=/dev/zero of=/EMPTY bs=1M || true
rm -f /EMPTY
sync
