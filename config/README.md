# Config (Stow package)

This directory is a GNU Stow package that maps into `$HOME`.

## Layout

- `.config/` - application configs (alacritty, atuin, btop, dunst, ghostty, htop, hypr, k9s, lazygit, nvim, swaync, wallpaper, waybar, wlogout, zed).
- `.zshrc`, `.gitconfig`, `.npmrc` - shell/tool dotfiles in home directory.
- `scripts/check-stow.sh` - symlink/health check used by `make check-dotfiles`.
- `Makefile`, `README.md`, `scripts/` - repo-only files ignored by stow via `.stow-local-ignore`.

## Usage

```bash
make help
make install-stow
make check-dotfiles
make install-dotfiles    # safe default: stow --restow
make adopt-dotfiles      # explicit recovery only; review git diff afterwards
```

## Ownership and generated files

- Hand-managed: most files in `.config/`, `.zshrc`, `.gitconfig`, `.npmrc`.
- Machine/editor-generated: avoid committing transient state. `config/.config/zed/settings_backup.json` is ignored.
- Neovim `lazy-lock.json` is currently ignored by repo `.gitignore`. This favors floating plugin updates; commit it if you want reproducible Neovim plugin versions.

## Safety notes

- Do not use `--adopt` as a normal workflow; it can pull unexpected local changes into the repo.
- Run `make check-dotfiles` before/after restowing when troubleshooting conflicts.
