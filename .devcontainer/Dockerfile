FROM ubuntu:20.04

# Avoid interactive prompts during package installation
ARG DEBIAN_FRONTEND=noninteractive

# Install system dependencies
RUN apt-get update && apt-get install -y \
    # AMBF dependencies
    libasound2-dev \
    libgl1-mesa-dev \
    xorg-dev \
    cmake \
    build-essential \
    git \
    # Additional development tools
    curl \
    wget \
    vim \
    nano \
    htop \
    pkg-config \
    # X11 and GUI support
    x11-apps \
    mesa-utils \
    libglu1-mesa-dev \
    # Cleanup
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Create a non-root user
ARG USERNAME=vscode
ARG USER_UID=1000
ARG USER_GID=$USER_UID

RUN groupadd --gid $USER_GID $USERNAME \
    && useradd --uid $USER_UID --gid $USER_GID -m $USERNAME \
    && apt-get update \
    && apt-get install -y sudo \
    && echo $USERNAME ALL=\(root\) NOPASSWD:ALL > /etc/sudoers.d/$USERNAME \
    && chmod 0440 /etc/sudoers.d/$USERNAME

# Set the working directory
WORKDIR /workspaces/gesture-surg-robot

# Switch to the non-root user
USER $USERNAME

# Set environment variables for X11 forwarding
ENV DISPLAY=:0
ENV QT_X11_NO_MITSHM=1
ENV XAUTHORITY=/tmp/.docker.xauth

# Copy workspace files (done by devcontainer automatically)
# The actual workspace will be mounted at runtime

# Default command
CMD ["/bin/bash"] 