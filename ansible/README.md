# Ansible

Ansible playbooks for provisioning an Arch-based desktop environment.

## Entrypoints

```bash
make help
make prep               # install required collections
make setup-desktop      # full desktop provisioning
make install-desktop    # refresh desktop manifest + Go/Cargo tools
make check              # lint/static checks + ping --check
```

## Package export/import

```bash
make export-packages        # pacman -Qqe | sort -u > playbooks/packages/desktop.txt
make export-go-packages     # parse history/atuin and update go.yaml
make export-cargo-packages  # parse history/atuin and update rust.yaml
```

`desktop.txt` is treated as a manifest of explicitly installed package names. The install playbook trims/comments/blank lines, validates package name characters, dedupes, and sorts before installing. Review exported diffs, especially on machines with hardware-specific packages.

## Notes

- Playbooks target `127.0.0.1` with `--connection=local` by default.
- Some tasks are machine-specific (AMD, audio stack, GRUB). Run selectively when adapting to another machine.
- Prefer `ansible-playbook --check --diff` for dry-runs where supported.
