# shellcheck shell=bash
# The base box has no Docker, so install it before the Kind, K3d and CI/CD scripts run.
set -euo pipefail
if ! command -v docker >/dev/null 2>&1; then
  export DEBIAN_FRONTEND=noninteractive
  apt-get update -qq
  apt-get install -y -qq docker.io
fi
systemctl enable --now docker
usermod -aG docker vagrant
