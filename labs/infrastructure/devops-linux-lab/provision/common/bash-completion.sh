# shellcheck shell=bash
# The only package the clean practice VMs get: tab completion for commands and options.
set -euo pipefail
if [ -f /usr/share/bash-completion/bash_completion ]; then
  echo "bash-completion already installed"
  exit 0
fi
if command -v apt-get >/dev/null 2>&1; then
  export DEBIAN_FRONTEND=noninteractive
  apt-get update -qq
  apt-get install -y -qq bash-completion
elif command -v dnf >/dev/null 2>&1; then
  dnf install -y bash-completion
elif command -v zypper >/dev/null 2>&1; then
  zypper --non-interactive install bash-completion
fi
