#!/usr/bin/env bash
# Publish the built boxes: Linux to a public GitHub release, Windows to your
# private MEGA folder. Needs "gh auth login" and an rclone remote named mega.
# Only the boxes you have built are published; the others are left as they are.
#
#   BUILD_DIR=~/Projects/packer-boxes/tools/packer ./publish.sh
#   VERSION=1.1.0 ./publish.sh      after rebuilding boxes
#   FORCE=1 ./publish.sh            replace boxes that are already released
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo_root=$(cd "$here/../.." && pwd)
build=${BUILD_DIR:-$here}
version=${VERSION:-1.0.0}
tag="boxes-v$version"
repo=solo2121/security-engineering-lab
remote=${REMOTE:-mega:vagrant-boxes}
linux="ubuntu-2404 rocky-10 almalinux-10 kali-rolling opnsense"
windows="windows-server-2022 windows-11"

box_file() { echo "$build/$1/output/$1-libvirt.box"; }
have() {
  local name
  for name in "$@"; do
    if [ -f "$(box_file "$name")" ]; then printf '%s ' "$name"; else echo "Not built, skipping: $name" >&2; fi
  done
}
# shellcheck disable=SC2086
linux=$(have $linux)
# shellcheck disable=SC2086
windows=$(have $windows)
[ -n "$linux$windows" ] || { echo "No boxes found in $build" >&2; exit 1; }

# Check everything before uploading anything.
command -v sha256sum >/dev/null || { echo "Install sha256sum first" >&2; exit 1; }
if [ -n "$linux" ]; then
  command -v gh >/dev/null || { echo "Install gh first" >&2; exit 1; }
  gh auth status >/dev/null 2>&1 || { echo "Run: gh auth login" >&2; exit 1; }
fi
if [ -n "$windows" ]; then
  command -v rclone >/dev/null || { echo "Install rclone first" >&2; exit 1; }
  remotes=$(rclone listremotes)
  grep -qx "${remote%%:*}:" <<<"$remotes" ||
    { echo "No rclone remote '${remote%%:*}'. Run: rclone config" >&2; exit 1; }
fi
for name in $linux; do
  size=$(stat -c %s "$build/$name/output/$name-libvirt.box")
  [ "$size" -lt 2147483648 ] || { echo "$name is over GitHub's 2 GiB limit" >&2; exit 1; }
done

# A released box must not change under the same version: anyone holding the old
# catalog would get a checksum error. A box that is already there and identical
# is skipped, so running this again after a failed upload is safe.
released=""
if [ -n "$linux" ] && gh release view "$tag" --repo "$repo" >/dev/null 2>&1; then
  released=$(gh api "repos/$repo/releases/tags/$tag" --jq '.assets[] | "\(.name) \(.digest)"')
fi
declare -A sums uploaded
for name in $linux; do
  asset="$name-libvirt.box"
  sums[$name]=$(sha256sum "$build/$name/output/$asset" | cut -d' ' -f1)
  current=$(awk -v a="$asset" '$1 == a { print $2 }' <<<"$released")
  if [ "$current" = "sha256:${sums[$name]}" ]; then
    uploaded[$name]=yes
  elif [ -n "$current" ] && [ "${FORCE:-0}" != 1 ]; then
    echo "$asset is already in $tag and yours is different." >&2
    echo "Use a new version (VERSION=1.1.0 ./publish.sh) or replace it with FORCE=1." >&2
    exit 1
  fi
done

[ -z "$linux" ] || gh release view "$tag" --repo "$repo" >/dev/null 2>&1 ||
  gh release create "$tag" --repo "$repo" --latest=false --title "Vagrant boxes $version" \
    --notes "libvirt boxes built from tools/packer. Known default passwords: isolated labs only."

mkdir -p "$repo_root/boxes"
for name in $linux; do
  file="$build/$name/output/$name-libvirt.box"
  sum=${sums[$name]}
  if [ -z "${uploaded[$name]:-}" ]; then
    gh release upload "$tag" "$file" --repo "$repo" --clobber
  fi
  cat > "$repo_root/boxes/$name.json" <<JSON
{
  "name": "solo2121/$name",
  "versions": [
    {
      "version": "$version",
      "providers": [
        {
          "name": "libvirt",
          "url": "https://github.com/$repo/releases/download/$tag/$name-libvirt.box",
          "checksum_type": "sha256",
          "checksum": "$sum"
        }
      ]
    }
  ]
}
JSON
  # Point the weekly availability check at this box's release.
  sed -i "s#/releases/download/boxes-v[^/]*/$name-libvirt.box#/releases/download/$tag/$name-libvirt.box#" \
    "$repo_root/scripts/box_manifest.json"
done

# Windows: private copy only. Do not create share links for these.
for name in $windows; do
  file="$build/$name/output/$name-libvirt.box"
  rclone copy --progress "$file" "$remote"
  (cd "$(dirname "$file")" && sha256sum "$(basename "$file")") | rclone rcat "$remote/$name-libvirt.box.sha256"
done

echo "Done. Now commit and push boxes/ and scripts/box_manifest.json."
