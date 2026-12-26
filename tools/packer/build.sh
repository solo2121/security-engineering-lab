#!/usr/bin/env bash
# Build a box, add it to Vagrant, then prove that "vagrant up" works with it.
#
#   ./build.sh ubuntu-2404              libvirt
#   ./build.sh ubuntu-2404 virtualbox
#   ./build.sh all                      every Linux box, then Windows if ISO is set
#
# OPNsense: OPNSENSE=~/iso/OPNsense-XX-nano-amd64.img.bz2 ./build.sh opnsense  (libvirt)
# Windows:  ISO=~/iso/server2022.iso VIRTIO=~/iso/virtio-win.iso ./build.sh windows-server-2022
#          Also: windows-11 (with its own ISO)
set -euo pipefail
cd "$(dirname "$(realpath "$0")")"

LINUX="ubuntu-2404 rocky-10 almalinux-10 kali-rolling"
box=${1:?usage: ./build.sh <box|all> [libvirt|virtualbox]}
provider=${2:-libvirt}
case $provider in
  libvirt) only='qemu.*' ;;
  virtualbox) only='virtualbox-iso.*' ;;
  *) echo "Unknown provider: $provider" >&2; exit 1 ;;
esac

# A cut-off password hash only shows up half an hour into the install.
check_hash() {
  local hash salt
  hash=$(sed -nE "s/^ *password: *['\"]([^'\"]+)['\"].*/\1/p" ubuntu-2404/http/user-data)
  salt=$(printf '%s' "$hash" | cut -d'$' -f3)
  [ "$(openssl passwd -6 -salt "$salt" vagrant)" = "$hash" ] || {
    echo "The hash in ubuntu-2404/http/user-data is not for 'vagrant'." >&2
    echo "Replace it with the output of: openssl passwd -6 vagrant" >&2
    exit 1
  }
}

smoke_test() {
  local name=$1 dir check
  dir=$(mktemp -d)
  cat > "$dir/Vagrantfile" <<VF
Vagrant.configure("2") do |config|
  config.vm.box = "$name"
  config.vm.box_version = "0" # the box just built, not a downloaded release
end
VF
  if [[ $name == *opnsense* ]]; then
    # "vagrant ssh -c" needs a key, and this box logs in with a password,
    # so run the check as a provisioner instead.
    cat >> "$dir/Vagrantfile" <<'VF'
Vagrant.configure("2") do |config|
  config.vm.provision "shell", inline: "ifconfig vtnet0", privileged: false
end
VF
    check='vagrant provision'
  elif [[ $name == *windows* ]]; then
    check='vagrant winrm -c hostname'
  else
    check='vagrant ssh -c "ip -4 addr show eth0 && sudo -n true"'
  fi
  echo "==> Testing $name with vagrant up and a reboot"
  if (cd "$dir" && vagrant up --provider "$provider" && eval "$check" &&
      vagrant reload && eval "$check"); then
    (cd "$dir" && vagrant destroy -f)
    rm -rf "$dir"
    echo "PASSED: $name"
    # Vagrant prefers the highest version, so a downloaded release would win.
    if grep "^$name " <<<"$(vagrant box list)" | grep -v ", 0[,)]" >/dev/null; then
      echo "Note: you also have a downloaded release of $name, which the labs will use."
      echo "To use your build: vagrant box remove $name --box-version <release version>"
    fi
  else
    echo "FAILED: $name. The test VM is left in $dir for you to inspect." >&2
    return 1
  fi
}

build_one() {
  local b=$1 file vars=()
  [ -f "$b/$b.pkr.hcl" ] || { echo "No such box: $b" >&2; return 1; }
  file="$b/output/$b-$provider.box"
  if [ "$b" = ubuntu-2404 ]; then check_hash; fi
  if [ "$b" = opnsense ] && [ "$provider" != libvirt ]; then
    echo "opnsense is built for libvirt only." >&2
    return 1
  fi
  if [ ! -f "$file" ]; then
    if [ "$b" = opnsense ]; then
      : "${OPNSENSE:?set OPNSENSE to the nano image (.img.bz2) from opnsense.org}"
      bunzip2 -ck "$OPNSENSE" > "$b/image.img" || return 1
      vars=(-var "image=$PWD/$b/image.img")
    fi
    if [[ $b == windows-* ]]; then
      : "${ISO:?set ISO to the Windows evaluation ISO for $b}"
      : "${VIRTIO:?set VIRTIO to virtio-win.iso}"
      "$b/prepare-drivers.sh" "$VIRTIO" || return 1
      vars=(-var "iso_url=$(realpath "$ISO")"
        -var "iso_checksum=sha256:$(sha256sum "$ISO" | cut -d' ' -f1)")
    fi
    # Packaging writes a copy of the whole disk to the temp folder. /tmp is often
    # held in RAM and too small for that, so use a folder on the real disk.
    local tmp="${PACKER_BUILD_TMP:-$HOME/.cache/packer-tmp}"
    mkdir -p "$tmp" || return 1
    # -force replaces what an earlier failed build left behind.
    if ! (cd "$b" && export TMPDIR="$tmp" && packer init . &&
      packer validate "${vars[@]}" . &&
      packer build -force -only="$only" "${vars[@]}" .); then
      rm -f "$file" # a half-written box must not be used by the next run
      return 1
    fi
  fi
  vagrant box add --force --name "solo2121/$b" "$file" || return 1
  smoke_test "solo2121/$b"
}

if [ "$box" = all ]; then
  failed=()
  list=$LINUX
  if [ -n "${ISO:-}" ]; then list="$list windows-server-2022"; fi
  if [ -n "${OPNSENSE:-}" ] && [ "$provider" = libvirt ]; then list="$list opnsense"; fi
  for b in $list; do
    ( build_one "$b" ) || failed+=("$b")
  done
  [ ${#failed[@]} -eq 0 ] || { echo "Failed: ${failed[*]}" >&2; exit 1; }
else
  build_one "$box"
fi
