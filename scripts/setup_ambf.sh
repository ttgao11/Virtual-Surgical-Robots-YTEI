#!/bin/bash
set -euo pipefail

echo "=== AMBF Setup Script ==="
echo "Installing system dependencies..."

# Install system dependencies
sudo apt-get update
sudo apt-get install -y libasound2-dev libgl1-mesa-dev xorg-dev cmake build-essential git

echo "System dependencies installed successfully."

# Navigate to ambf directory and update submodules
echo "Updating git submodules..."
cd ambf
git submodule update --init --recursive
cd ..

echo "Git submodules updated successfully."

# Build AMBF
echo "Building AMBF..."
mkdir -p ambf/build
cd ambf/build
cmake ..
make -j$(nproc)
cd ../..

echo "AMBF built successfully!"
echo "Simulator path: $(pwd)/ambf/bin/lin-x86_64/ambf_simulator" 