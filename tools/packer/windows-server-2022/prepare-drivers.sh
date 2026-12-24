#!/usr/bin/env bash
# Extract the storage and network drivers from the virtio-win ISO.
# Usage: ./prepare-drivers.sh /path/to/virtio-win.iso
set -euo pipefail

iso=${1:?usage: $0 /path/to/virtio-win.iso}
here=$(cd "$(dirname "$0")" && pwd)
command -v xorriso >/dev/null || { echo "Install xorriso" >&2; exit 1; }

# xorriso, not bsdtar: many files on virtio-win.iso are hard links, and bsdtar
# cannot extract one folder of them.
# shellcheck disable=SC2043 # one driver set today
for os in 2k22; do
  for drv in viostor NetKVM; do
    out="$here/drivers/$os/$drv"
    if [ -d "$out" ]; then chmod -R u+w "$out"; rm -rf "$out"; fi
    mkdir -p "$(dirname "$out")"
    xorriso -osirrox on -indev "$iso" -extract "/$drv/$os/amd64" "$out"
    chmod -R u+w "$out"
    ls "$out"/*.inf >/dev/null
  done
done
echo "Drivers ready in $here/drivers"
