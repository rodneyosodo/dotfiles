SHELL := /usr/bin/env bash
TARGET ?= $(HOME)
STOW_FLAGS ?= --verbose=1

.PHONY: install-stow install-dotfiles restow-dotfiles adopt-dotfiles check-dotfiles help

install-stow: ## Install GNU Stow if not already installed
	@echo "Installing stow"
	@if ! command -v stow >/dev/null 2>&1; then \
		if command -v yay >/dev/null 2>&1; then \
			yay -S --needed --noconfirm stow; \
		elif command -v pacman >/dev/null 2>&1; then \
			sudo pacman -S --needed --noconfirm stow; \
		elif command -v apt-get >/dev/null 2>&1; then \
			sudo apt-get update && sudo apt-get install -y stow; \
		else \
			echo "No supported package manager found for stow installation" >&2; exit 1; \
		fi; \
	else \
		echo "Stow is already installed"; \
	fi

install-dotfiles: restow-dotfiles ## Install dotfiles using stow (safe default)

restow-dotfiles: ## Restow dotfiles without adopting existing files
	@echo "Restowing dotfiles into $(TARGET)"
	@stow $(STOW_FLAGS) --restow -t "$(TARGET)" .

adopt-dotfiles: ## Explicit recovery: adopt existing files into repo, then restow
	@echo "Adopting existing dotfiles into repo (review git diff afterwards)"
	@stow $(STOW_FLAGS) --adopt -t "$(TARGET)" .
	@stow $(STOW_FLAGS) --restow -t "$(TARGET)" .

check-dotfiles: ## Simulate stow and check expected symlinks
	@echo "Simulating stow into $(TARGET)"
	@stow --simulate --verbose=1 --restow -t "$(TARGET)" .
	@bash ./scripts/check-stow.sh "$(TARGET)"

help: ## Show this help message
	@which awk > /dev/null || (echo "awk not found. Please install it from https://www.gnu.org/software/gawk/manual/gawk.html" && exit 1)
	@awk 'BEGIN {FS = ":.*##"; printf "\nUsage:\n  make \033[36m<target>\033[0m\n"} /^[$$()% a-zA-Z_-]+:.*?##/ { printf "  \033[36m%-28s\033[0m %s\n", $$1, $$2 } /^##@/ { printf "\n\033[1m%s\033[0m\n", substr($$0, 5) } ' $(MAKEFILE_LIST)
