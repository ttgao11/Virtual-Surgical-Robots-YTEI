#!/bin/bash
set -euo pipefail

echo "=== dVRK Launcher Script ==="

# Default indices for ECM/PSM/MTM
DEFAULT_INDICES="4,5,6"
SIMULATOR_PATH="ambf/bin/lin-x86_64/ambf_simulator"
LAUNCH_YAML="ambf/ambf_models/descriptions/launch.yaml"

# Check if simulator exists
if [[ ! -f "$SIMULATOR_PATH" ]]; then
    echo "Error: AMBF simulator not found at $SIMULATOR_PATH"
    echo "Please run 'make build-ambf' first."
    exit 1
fi

# Try to auto-detect indices from launch.yaml
INDICES="$DEFAULT_INDICES"
if [[ -f "$LAUNCH_YAML" ]]; then
    echo "Attempting to auto-detect dVRK indices from $LAUNCH_YAML..."
    
    # Simple parsing attempt - look for common dVRK device patterns
    # This is a basic implementation, may need refinement based on actual YAML structure
    if grep -q "dvrk\|ECM\|PSM\|MTM" "$LAUNCH_YAML" 2>/dev/null; then
        # Try to extract numeric indices, fallback to default if parsing fails
        DETECTED=$(grep -o "world.*[0-9]\+\|index.*[0-9]\+" "$LAUNCH_YAML" 2>/dev/null | grep -o "[0-9]\+" | head -3 | tr '\n' ',' | sed 's/,$//' || echo "")
        if [[ -n "$DETECTED" ]]; then
            INDICES="$DETECTED"
            echo "Auto-detected indices: $INDICES"
        else
            echo "Could not parse indices from $LAUNCH_YAML, using default: $DEFAULT_INDICES"
        fi
    else
        echo "No dVRK devices found in $LAUNCH_YAML, using default: $DEFAULT_INDICES"
    fi
else
    echo "Launch YAML not found at $LAUNCH_YAML, using default indices: $DEFAULT_INDICES"
fi

echo "Launching AMBF simulator with indices: $INDICES"
echo "Command: $SIMULATOR_PATH -l $INDICES"
echo ""

# Launch the simulator
exec "$SIMULATOR_PATH" -l "$INDICES" 