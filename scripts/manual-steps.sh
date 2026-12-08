#!/usr/bin/env bash
set -euo pipefail

cat << 'EOF'
Manual / post-install checklist
===============================

[ ] Brave: join sync chain and verify profile/data sync.
[ ] Browser: sign into Google account(s) as needed.
[ ] Vaultwarden/Bitwarden: log in and confirm browser extension unlock.
[ ] Syncthing: pair devices and verify required folders.
[ ] Flameshot: set keybindings (Print, Ctrl+Print) in desktop settings.
[ ] Tailscale: run `sudo tailscale up --ssh` and verify `tailscale status`.
[ ] Atuin: run `atuin login` and `atuin sync` if using shell history sync.
[ ] SSH/GPG: restore keys from secure backup; verify `ssh -T git@github.com`.
[ ] Hardware-specific: review AMD/audio/power settings for this machine.

Tip: automate desktop keybindings where possible with your desktop environment's CLI
(e.g., gsettings/dconf for GNOME, hyprctl/hypr config for Hyprland).
EOF
