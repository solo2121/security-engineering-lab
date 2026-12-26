#!/usr/bin/env bash
# Grow the root LVM volume into the space Vagrant added to the disk.
set -euo pipefail

root=$(findmnt -no SOURCE /)
lvs "$root" >/dev/null 2>&1 || { echo "Root is not on LVM, nothing to grow"; exit 0; }
pv=$(pvs --noheadings -o pv_name | awk 'NR == 1 { print $1 }')
# -d: without it lsblk also lists the volumes on top of this partition.
disk="/dev/$(lsblk -dno PKNAME "$pv")"
part=$(cat "/sys/class/block/$(basename "$pv")/partition")

# growpart exits 1 when there is nothing left to grow.
growpart "$disk" "$part" || [ $? -eq 1 ]
pvresize "$pv"
if [ "$(vgs --noheadings -o vg_free_count | awk 'NR == 1 { print $1 }')" -gt 0 ]; then
  lvextend -r -l +100%FREE "$root"
fi
df -h /
