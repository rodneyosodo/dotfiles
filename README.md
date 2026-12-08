# Dotfiles

Personal Arch Linux dotfiles and provisioning automation. This repository is split into:

- `ansible/` - Ansible playbooks for system/package provisioning.
- `config/` - GNU Stow package containing dotfiles (`.config/*`, `.zshrc`, `.gitconfig`, `.npmrc`, etc.).
- `scripts/` - Repo maintenance scripts (lint, manual checklist).
- `ansible/scripts/test_export_packages.py` - Unit tests for the Ansible package export helper.

## Quickstart

```bash
git clone https://github.com/rodneyosodo/dotfiles.git
cd dotfiles

# Install Ansible (Arch: pacman, Debian/Ubuntu: apt-get)
bash install.sh

# Apply full desktop provisioning
make apply

# Install/stow dotfiles
cd config
make install-stow
make check-dotfiles
make install-dotfiles
```

## Common commands

From repo root:

```bash
make bootstrap      # install Ansible
make apply          # run ansible/setup-desktop
make export         # export pacman/go/cargo manifests
make lint           # shellcheck/shfmt/ruff/yamllint/ansible-lint (if installed)
make test           # python unit tests
make check          # lint + tests + stow check + ansible check
make manual-steps   # print post-install manual checklist
```

From `ansible/`:

```bash
make help
make prep
make setup-desktop
make install-desktop
make export-packages
make export-go-packages
make export-cargo-packages
make check
```

From `config/`:

```bash
make help
make install-stow
make check-dotfiles
make install-dotfiles   # safe default: stow --restow
make adopt-dotfiles     # explicit recovery: imports existing files into repo
```

## Ansible responsibilities

- `playbooks/yay.yaml` - installs yay AUR helper.
- `playbooks/pacman.yaml` - pacman config, system update/upgrade, preload, paccache.
- `playbooks/packages/desktop.yaml` - installs desktop manifest packages, desktop services, reflector; uses temporary passwordless sudo for pacman only during AUR install block and removes it afterwards.
- `playbooks/amd.yaml` - AMD GPU packages and GRUB update.
- `playbooks/audio.yaml` - Bluetooth/audio packages and services.
- `playbooks/docker.yaml` - Docker packages/service and adds current user to docker group.
- `playbooks/go.yaml` - Go toolchain and Go CLI tools.
- `playbooks/rust.yaml` - Rust toolchains/components and Cargo tools.
- `playbooks/environment.yaml`, `playbooks/ping.yaml` - optional environment/ping helpers.

`make setup-desktop` runs the full desktop path. `make install-desktop` refreshes desktop manifest + Go/Cargo tools without base system/audio/AMD steps.

## Package manifests

- `ansible/playbooks/packages/desktop.txt` is the desktop package manifest. Export with `make -C ansible export-packages` (uses `pacman -Qqe | sort -u`).
- Go tools are managed in `ansible/playbooks/go.yaml` via `ansible/scripts/export_packages.py`.
- Cargo tools are managed in `ansible/playbooks/rust.yaml` via `ansible/scripts/export_packages.py`.

The export script normalizes Go installs to `@latest` and prefers `cargo install --locked` over `--force` when both are seen. Review generated diffs before committing.

## Dotfiles / Stow

`config/` is a stow package rooted at your home directory. Examples:

- `config/.zshrc` -> `~/.zshrc`
- `config/.gitconfig` -> `~/.gitconfig`
- `config/.config/nvim/*` -> `~/.config/nvim/*`

Use `make install-dotfiles` (`stow --restow`) for normal operation. Avoid `--adopt` unless intentionally importing unmanaged local files; `make adopt-dotfiles` is explicit and should be followed by `git diff`.

## Generated files and reproducibility

- `config/.config/nvim/lazy-lock.json` is ignored by git: Neovim plugin versions float. Commit it if you want pinned plugin reproducibility.
- `config/.config/zed/settings_backup.json` is ignored because it is editor-generated backup state.
- Package/tool installs favor explicit manifests over `state: latest` where practical; some tool installers (`go install @latest`, `cargo install --force`) are still convenience-oriented. Pin versions when reproducibility is more important than freshness.

## Secrets and personal assumptions

- Do not commit SSH/GPG private keys, tokens, `.env` secrets, or vault exports.
- Hardware/machine-specific values (hostname, disk layout, timezone, GPU/audio) should be reviewed before applying on a new machine.
- `docker.yaml` uses the current Ansible user by default; override variables when needed.

## Manual/post-install checklist

Run `make manual-steps` for a checklist covering Brave sync, Vaultwarden, Syncthing, Flameshot keybindings, Tailscale, Atuin, and key restoration.

## Personal Arch install reference (machine-specific)

The following notes are my personal bootstrap reference. Review and adapt before using on another machine.

<details>
<summary>Arch install notes</summary>

```bash
# writing an ISO image to a USB stick using the dd command
sudo dd if=archlinux-x86_64.iso of=/dev/sdc bs=1M conv=sync status=progress
```

After booting into Arch, connect to the internet using `iwctl`:

```bash
iwctl
device list
station wlan0 scan
station wlan0 get-networks
station wlan0 connect <SSID>
ping rodneyosodo.com
```

Example `archinstall` config (personal, hardware-specific):

```json
{
  "additional-repositories": ["multilib"],
  "archinstall-language": "English",
  "audio_config": { "audio": "pulseaudio" },
  "bootloader": "Grub",
  "config_version": "3.0.2",
  "hostname": "elgon",
  "kernels": ["linux", "linux-lts"],
  "locale_config": { "kb_layout": "us", "sys_enc": "UTF-8", "sys_lang": "en_GB" },
  "network_config": { "type": "nm" },
  "ntp": true,
  "packages": ["git"],
  "profile_config": {
    "gfx_driver": "AMD / ATI (open-source)",
    "greeter": "sddm",
    "profile": {
      "custom_settings": { "GNOME": {}, "Hyprland": { "seat_access": "polkit" } },
      "details": ["GNOME", "Hyprland"],
      "main": "Desktop"
    }
  },
  "swap": true,
  "timezone": "Africa/Nairobi",
  "version": "3.0.2"
}
```

After install:

```bash
nmtui
cd dotfiles && bash install.sh
cd ansible && make setup-desktop
cd ../config && make install-stow && make install-dotfiles
sudo chsh --shell "$(which zsh)" "$USER"
sudo tailscale up --ssh
atuin login
atuin sync
```

</details>
