SHELL := /usr/bin/env bash
ANSIBLE_PLAYBOOK ?= ansible-playbook
ANSIBLE_GALAXY ?= ansible-galaxy
PYTHON ?= python3
CONNECTION ?= --connection=local
ASK_BECOME ?= --ask-become-pass

.PHONY: ping prep setup-desktop install-desktop export-packages export-go-packages export-cargo-packages lint check help

ping: ## Run a local Ansible ping
	$(ANSIBLE_PLAYBOOK) playbooks/ping.yaml $(CONNECTION)

prep: ## Install required Ansible collections
	$(ANSIBLE_GALAXY) collection install community.general kewlfft.aur

setup-desktop: prep ## Full desktop provisioning (system + packages + dev tools)
	$(ANSIBLE_PLAYBOOK) playbooks/yay.yaml $(CONNECTION) $(ASK_BECOME)
	$(ANSIBLE_PLAYBOOK) playbooks/pacman.yaml $(CONNECTION) $(ASK_BECOME)
	$(ANSIBLE_PLAYBOOK) playbooks/packages/desktop.yaml $(CONNECTION) $(ASK_BECOME)
	$(ANSIBLE_PLAYBOOK) playbooks/amd.yaml $(CONNECTION) $(ASK_BECOME)
	$(ANSIBLE_PLAYBOOK) playbooks/audio.yaml $(CONNECTION) $(ASK_BECOME)
	$(ANSIBLE_PLAYBOOK) playbooks/docker.yaml $(CONNECTION) $(ASK_BECOME)
	$(ANSIBLE_PLAYBOOK) playbooks/go.yaml $(CONNECTION)
	$(ANSIBLE_PLAYBOOK) playbooks/rust.yaml $(CONNECTION)

install-desktop: prep ## Install/update desktop manifest and dev tools (no base system/audio/amd)
	$(ANSIBLE_PLAYBOOK) playbooks/packages/desktop.yaml $(CONNECTION) $(ASK_BECOME)
	$(ANSIBLE_PLAYBOOK) playbooks/go.yaml $(CONNECTION)
	$(ANSIBLE_PLAYBOOK) playbooks/rust.yaml $(CONNECTION)

export-packages: ## Export explicitly installed pacman packages to desktop manifest
	pacman -Qqe | LC_ALL=C sort -u > playbooks/packages/desktop.txt

export-go-packages: ## Export installed go packages to playbooks/go.yaml
	$(PYTHON) scripts/export_packages.py go playbooks/go.yaml

export-cargo-packages: ## Export installed cargo packages to playbooks/rust.yaml
	$(PYTHON) scripts/export_packages.py cargo playbooks/rust.yaml

lint: ## Lint Ansible and Python scripts (requires ansible-lint, yamllint, ruff)
	$(PYTHON) -m py_compile scripts/export_packages.py
	@if command -v ruff >/dev/null 2>&1; then ruff check scripts/export_packages.py; else echo "ruff not installed; skipping" >&2; fi
	@if command -v yamllint >/dev/null 2>&1; then yamllint -c ../.yamllint.yml .; else echo "yamllint not installed; skipping" >&2; fi
	@if command -v ansible-lint >/dev/null 2>&1; then ansible-lint; else echo "ansible-lint not installed; skipping" >&2; fi

check: lint ## Run non-destructive checks
	$(ANSIBLE_PLAYBOOK) playbooks/ping.yaml $(CONNECTION) --check

help: ## Show this help message
	@which awk > /dev/null || (echo "awk not found. Please install it from https://www.gnu.org/software/gawk/manual/gawk.html" && exit 1)
	@awk 'BEGIN {FS = ":.*##"; printf "\nUsage:\n  make \033[36m<target>\033[0m\n"} /^[$$()% a-zA-Z_-]+:.*?##/ { printf "  \033[36m%-28s\033[0m %s\n", $$1, $$2 } /^##@/ { printf "\n\033[1m%s\033[0m\n", substr($$0, 5) } ' $(MAKEFILE_LIST)
