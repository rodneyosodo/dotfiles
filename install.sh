#!/usr/bin/env bash
set -euo pipefail

if command -v pacman > /dev/null 2>&1; then
  sudo pacman -S --needed --noconfirm ansible
elif command -v apt-get > /dev/null 2>&1; then
  sudo apt-get update
  sudo apt-get install -y ansible
else
  echo "Unsupported package manager: expected pacman or apt-get" >&2
  exit 1
fi

echo "Ansible installed. Next: cd ansible && make setup-desktop"
