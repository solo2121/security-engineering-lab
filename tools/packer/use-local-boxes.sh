# shellcheck shell=bash
# Point the lab at the boxes you built. Load it, do not run it:
#   source use-local-boxes.sh
# Only boxes found in "vagrant box list" are used; all others keep the lab default.
# Works in bash and zsh.

_boxes="$(vagrant box list)"
_provider="${VAGRANT_DEFAULT_PROVIDER:-libvirt}"

_has() {
  printf '%s\n' "$_boxes" | grep -q "^local/$1 .*($_provider,"
}

_use() {  # box, variable
  if _has "$1"; then
    export "$2=local/$1"
    echo "  $2=local/$1"
  else
    echo "  $2: lab default (local/$1 not built for $_provider)"
  fi
}

echo "Boxes for $_provider:"
_use ubuntu-2404 UBUNTU2404_BOX
_use rocky-10 ROCKY_BOX
_use almalinux-10 ALMA_BOX
_use kali-rolling KALI_BOX
if _has kali-rolling; then export KALI_BOX_VERSION=0; fi
_use windows-server-2022 WIN2022_BOX
_use windows-10 WIN10_BOX
_use windows-11 WIN11_BOX
_use opnsense OPNSENSE_BOX

unset _boxes _provider
unset -f _has _use
