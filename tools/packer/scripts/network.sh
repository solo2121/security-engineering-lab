#!/usr/bin/env bash
# The network card gets a different name in the Vagrant VM than in the build VM.
# Use eth0 naming and DHCP so the box always comes up with a network.
set -euxo pipefail

if command -v grubby >/dev/null; then
  grubby --update-kernel=ALL --args="net.ifnames=0 biosdevname=0"
  rm -f /etc/NetworkManager/system-connections/*
  # Write the eth0 profile ourselves. Some installs do not create one on boot.
  mkdir -p /etc/NetworkManager/system-connections
  cat > /etc/NetworkManager/system-connections/eth0.nmconnection <<'NM'
[connection]
id=eth0
type=ethernet
interface-name=eth0

[ipv4]
method=auto

[ipv6]
method=auto
NM
  chmod 600 /etc/NetworkManager/system-connections/eth0.nmconnection
else
  mkdir -p /etc/default/grub.d
  echo 'GRUB_CMDLINE_LINUX="$GRUB_CMDLINE_LINUX net.ifnames=0 biosdevname=0"' \
    > /etc/default/grub.d/99-vagrant.cfg
  update-grub
  if [ -d /etc/netplan ]; then
    mkdir -p /etc/cloud/cloud.cfg.d
    echo 'network: {config: disabled}' > /etc/cloud/cloud.cfg.d/99-disable-network.cfg
    rm -f /etc/netplan/*.yaml
    cat > /etc/netplan/01-vagrant.yaml <<'NET'
network:
  version: 2
  ethernets:
    eth0:
      dhcp4: true
NET
    chmod 600 /etc/netplan/01-vagrant.yaml
  else
    cat > /etc/network/interfaces <<'NET'
source /etc/network/interfaces.d/*

auto lo
iface lo inet loopback

allow-hotplug eth0
iface eth0 inet dhcp
NET
  fi
fi
