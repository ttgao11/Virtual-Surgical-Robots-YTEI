# Virtual Surgical Robots - AMBF + dVRK Setup

This repository provides a minimal setup for installing and building AMBF (Advanced Medical Robotics Framework) and launching the da Vinci (dVRK) surgical robot simulator with a single command.

## Prerequisites

- **Operating System**: Ubuntu 20.04 (or WSL2 with Ubuntu 20.04)
- **Git**: For cloning and managing submodules
- **Build tools**: Will be installed automatically via `make deps`

### For WSL2 Users
- Use Ubuntu 20.04 distribution
- GUI applications require WSLg (Windows 11) or an X server setup
- Ensure you have sufficient memory allocated to WSL2 (recommended: 8GB+)

## Quick Start

### Step 1: Install System Dependencies
```bash
make deps
```

### Step 2: Initialize AMBF Submodule
```bash
git submodule update --init --recursive
```

### Step 3: Build AMBF
```bash
make build-ambf
```

### Step 4: Launch dVRK Simulator
```bash
make run-dvrk
```

## One-liner Setup
```bash
make deps && git submodule update --init --recursive && make build-ambf && make run-dvrk
```

## Repository Structure

```
├── README.md
├── scripts/
│   ├── setup_ambf.sh      # Install deps, build AMBF
│   └── run_dvrk.sh        # Launch dVRK simulator
├── Makefile               # Build automation
├── .gitignore
└── ambf/                  # AMBF as git submodule
```

## Available Make Targets

- `make deps` - Install system dependencies
- `make build-ambf` - Build AMBF framework
- `make run-dvrk` - Launch dVRK simulator
- `make clean` - Clean build artifacts
- `make help` - Show available targets

## Simulator Launch Details

The dVRK simulator launches with device indices for ECM/PSM/MTM components:
- **Default indices**: 4,5,6
- **Auto-detection**: Attempts to read indices from `ambf/ambf_models/descriptions/launch.yaml`
- **Fallback**: Uses default indices if auto-detection fails

## Troubleshooting

### Simulator won't start
```bash
# Check available options
./ambf/bin/lin-x86_64/ambf_simulator -h

# Verify device indices in launch configuration
cat ambf/ambf_models/descriptions/launch.yaml
```

### WSL2 GUI Issues
For WSL2 without WSLg, set up X server forwarding:

1. Install an X server on Windows (e.g., VcXsrv, Xming)
2. Set display environment:
   ```bash
   export DISPLAY=$(cat /etc/resolv.conf | grep nameserver | awk '{print $2}'):0
   ```
3. Allow X server connections:
   ```bash
   xhost +local:
   ```

### Build Errors
- Ensure all dependencies are installed: `make deps`
- Clean and rebuild: `make clean && make build-ambf`
- Check available disk space (AMBF build requires several GB)

### Permission Issues
```bash
# Make scripts executable
chmod +x scripts/*.sh
```

## Docker Support

This repository includes optional devcontainer support for consistent development environments. See `.devcontainer/` directory for Docker-based setup with GUI forwarding instructions.

## What's Next

This is Step 1 of the surgical robotics setup. Future steps will include:
- Python integration for robot control
- Custom gesture recognition modules
- Advanced simulation scenarios

## Contributing

This repository is set up for surgical robotics research and development. Please follow standard Git workflows when contributing.

---

**Note**: This setup currently focuses on the simulator build and launch. Python integration and advanced robotics features will be added in subsequent steps.
