#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

status=0

run() {
  echo "+ $*"
  if ! "$@"; then
    status=1
  fi
}

if command -v shellcheck > /dev/null 2>&1; then
  run shellcheck -x install.sh config/scripts/check-stow.sh scripts/lint.sh scripts/manual-steps.sh
else
  echo "shellcheck not installed; skipping" >&2
fi

if command -v shfmt > /dev/null 2>&1; then
  run shfmt -d -i 2 -ci -sr install.sh config/scripts/check-stow.sh scripts/lint.sh scripts/manual-steps.sh
else
  echo "shfmt not installed; skipping" >&2
fi

run python3 -m py_compile ansible/scripts/export_packages.py

if command -v ruff > /dev/null 2>&1; then
  run ruff check ansible/scripts
else
  echo "ruff not installed; skipping" >&2
fi

if command -v yamllint > /dev/null 2>&1; then
  run yamllint -c .yamllint.yml .
else
  echo "yamllint not installed; skipping" >&2
fi

if command -v ansible-lint > /dev/null 2>&1; then
  echo "+ (cd ansible && ansible-lint)"
  if ! (cd ansible && ansible-lint); then
    status=1
  fi
else
  echo "ansible-lint not installed; skipping" >&2
fi

exit "$status"
