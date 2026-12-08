#!/usr/bin/env bash
set -euo pipefail

TARGET="${1:-$HOME}"
CONFIG_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
errors=0

check_path() {
  local rel="$1"
  local src="$CONFIG_DIR/$rel"
  local dst="$TARGET/$rel"

  if [ ! -e "$src" ] && [ ! -L "$src" ]; then
    return 0
  fi

  if [ -L "$dst" ]; then
    local resolved expected
    resolved="$(readlink -f "$dst")"
    expected="$(readlink -f "$src")"
    if [ "$resolved" != "$expected" ]; then
      echo "MISMATCH: $dst -> $resolved (expected $expected)" >&2
      errors=$((errors + 1))
    else
      echo "OK: $dst"
    fi
  elif [ -d "$dst" ] && [ -d "$src" ] && [ ! -L "$src" ]; then
    # Stow descends into existing real directories instead of symlinking them.
    while IFS= read -r child; do
      check_path "${child#"$CONFIG_DIR"/}"
    done < <(find "$src" -mindepth 1 -maxdepth 1 | sort)
  elif [ -e "$dst" ]; then
    echo "NOT_A_SYMLINK: $dst exists but is not a symlink" >&2
    errors=$((errors + 1))
  else
    echo "MISSING: $dst" >&2
    errors=$((errors + 1))
  fi
}

# Top-level managed files/directories in config package, excluding repo-only files.
while IFS= read -r entry; do
  rel="${entry#"$CONFIG_DIR"/}"
  case "$rel" in
    .gitignore | .stow-local-ignore | Makefile | README.md | scripts) continue ;;
  esac
  check_path "$rel"
done < <(find "$CONFIG_DIR" -mindepth 1 -maxdepth 1 | sort)

if [ "$errors" -gt 0 ]; then
  echo "Stow health check failed with $errors issue(s)." >&2
  exit 1
fi

echo "Stow health check passed."
