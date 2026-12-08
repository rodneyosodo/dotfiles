SHELL := /usr/bin/env bash

.PHONY: bootstrap apply export lint test check help

bootstrap: ## Install Ansible bootstrap dependencies
	bash ./install.sh

apply: ## Apply full desktop provisioning (Ansible)
	$(MAKE) -C ansible setup-desktop

export: ## Export package manifests from current machine
	$(MAKE) -C ansible export-packages
	$(MAKE) -C ansible export-go-packages
	$(MAKE) -C ansible export-cargo-packages

lint: ## Run lint/static checks
	bash ./scripts/lint.sh

test: ## Run Python tests
	python3 -m unittest discover -s ansible/scripts -p 'test_*.py'

check: lint test ## Run non-destructive checks
	$(MAKE) -C config check-dotfiles TARGET="$$HOME"
	$(MAKE) -C ansible check

manual-steps: ## Print/check post-install manual steps
	bash ./scripts/manual-steps.sh

help: ## Show this help message
	@awk 'BEGIN {FS = ":.*##"; printf "\nUsage:\n  make \033[36m<target>\033[0m\n"} /^[a-zA-Z_-]+:.*?##/ { printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2 }' $(MAKEFILE_LIST)
