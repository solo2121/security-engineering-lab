#!/usr/bin/env bash
# Download one of your private Windows boxes from MEGA, add it to
# Vagrant as solo2121/<name>, and delete the downloaded file.
#
#   ./get-windows-box.sh windows-server-2022
#   ./get-windows-box.sh windows-10
#   ./get-windows-box.sh windows-11
set -euo pipefail
name=${1:?usage: ./get-windows-box.sh windows-server-2022|windows-10|windows-11}
remote=${REMOTE:-mega:vagrant-boxes}
version=${VERSION:-1.0.0}
file="$name-libvirt.box"

mkdir -p "$HOME/.cache"
tmp=$(mktemp -d "$HOME/.cache/getbox.XXXXXX")
trap 'rm -rf "$tmp"' EXIT

rclone copy --progress "$remote/$file" "$tmp"
rclone copy "$remote/$file.sha256" "$tmp"
(cd "$tmp" && sha256sum -c "$file.sha256")

cat > "$tmp/box.json" <<JSON
{"name": "solo2121/$name",
 "versions": [{"version": "$version",
   "providers": [{"name": "libvirt", "url": "file://$tmp/$file"}]}]}
JSON
vagrant box add --force "$tmp/box.json"
