# Makefile for AMBF + dVRK setup

.PHONY: deps build-ambf run-dvrk clean help

# Default target
all: help

# Install system dependencies
deps:
	@echo "Installing system dependencies..."
	sudo apt-get update
	sudo apt-get install -y libasound2-dev libgl1-mesa-dev xorg-dev cmake build-essential git

# Build AMBF (includes making scripts executable)
build-ambf:
	@echo "Making scripts executable..."
	chmod +x scripts/*.sh
	@echo "Building AMBF..."
	./scripts/setup_ambf.sh

# Run dVRK simulator
run-dvrk:
	@echo "Launching dVRK simulator..."
	./scripts/run_dvrk.sh

# Clean build artifacts
clean:
	@echo "Cleaning build artifacts..."
	rm -rf ambf/build/
	rm -rf ambf/bin/

# Show help
help:
	@echo "Available targets:"
	@echo "  deps       - Install system dependencies"
	@echo "  build-ambf - Build AMBF (includes making scripts executable)"
	@echo "  run-dvrk   - Launch dVRK simulator"
	@echo "  clean      - Clean build artifacts"
	@echo "  help       - Show this help message"
	@echo ""
	@echo "Quick start:"
	@echo "  make deps && git submodule update --init --recursive && make build-ambf && make run-dvrk" 