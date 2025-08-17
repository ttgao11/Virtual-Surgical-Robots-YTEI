# Docker Development Environment for AMBF + dVRK

This directory contains a DevContainer configuration for developing with AMBF in a consistent Ubuntu 20.04 environment.

## Quick Start with VS Code

1. Install the [Dev Containers extension](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)
2. Open this repository in VS Code
3. Press `Ctrl+Shift+P` (or `Cmd+Shift+P` on Mac) → "Dev Containers: Reopen in Container"
4. Wait for the container to build and AMBF to compile automatically

## Manual Docker Setup

### Build the Docker Image
```bash
docker build -t ambf-dvrk-dev .devcontainer/
```

### Run with GUI Support

#### For Linux (X11)
```bash
# Allow X server access
xhost +local:docker

# Run container with GUI support
docker run -it --rm \
  --net=host \
  --privileged \
  -e DISPLAY=$DISPLAY \
  -v /tmp/.X11-unix:/tmp/.X11-unix:rw \
  -v $(pwd):/workspaces/gesture-surg-robot \
  -w /workspaces/gesture-surg-robot \
  ambf-dvrk-dev
```

#### For WSL2 (Windows)
```bash
# Set up X server forwarding (if not using WSLg)
export DISPLAY=$(cat /etc/resolv.conf | grep nameserver | awk '{print $2}'):0

# Run container
docker run -it --rm \
  --net=host \
  --privileged \
  -e DISPLAY=$DISPLAY \
  -v /tmp/.X11-unix:/tmp/.X11-unix:rw \
  -v $(pwd):/workspaces/gesture-surg-robot \
  -w /workspaces/gesture-surg-robot \
  ambf-dvrk-dev
```

#### For macOS
```bash
# Install XQuartz first: https://www.xquartz.org/
# Allow connections from network clients in XQuartz preferences

# Get your IP address
IP=$(ifconfig en0 | grep inet | awk '$1=="inet" {print $2}')

# Allow X11 forwarding
xhost + $IP

# Run container
docker run -it --rm \
  --privileged \
  -e DISPLAY=$IP:0 \
  -v /tmp/.X11-unix:/tmp/.X11-unix:rw \
  -v $(pwd):/workspaces/gesture-surg-robot \
  -w /workspaces/gesture-surg-robot \
  ambf-dvrk-dev
```

## Inside the Container

Once inside the container, you can use the same commands as on a native Ubuntu system:

```bash
# Install dependencies (already done during container build)
make deps

# Initialize submodules
git submodule update --init --recursive

# Build AMBF
make build-ambf

# Launch simulator
make run-dvrk
```

## Troubleshooting

### GUI Applications Don't Start
- **Linux**: Ensure `xhost +local:docker` was run
- **WSL2**: Check if WSLg is available or X server is properly configured
- **macOS**: Verify XQuartz is running and network connections are allowed

### Permission Issues
The container runs as a non-root user (`vscode`) to match your local environment permissions.

### Display Issues
Test if GUI works with:
```bash
# Inside container
xclock
# or
glxgears
```

## What's Included

- Ubuntu 20.04 base image
- All AMBF dependencies pre-installed
- Development tools (cmake, build-essential, etc.)
- X11 and OpenGL support for GUI applications
- Non-root user setup for security
- VS Code extensions for C++, CMake, Python, and YAML

## Performance Notes

- The container uses `--privileged` for hardware access
- GUI forwarding may have some latency depending on your system
- AMBF compilation happens during container creation for faster startup 