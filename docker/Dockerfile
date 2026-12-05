# Native ARM64 (Apple Silicon M4) Firmware Analysis & OpenWrt Build Environment
FROM --platform=linux/arm64 ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive \
    RUSTUP_HOME=/opt/rustup \
    CARGO_HOME=/opt/cargo \
    PATH="/opt/cargo/bin:${PATH}"

# Base system, OpenWrt build deps, SquashFS/MTD/DTB tools, QEMU user-mode emulation
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    ca-certificates \
    clang \
    cmake \
    cpio \
    curl \
    device-tree-compiler \
    file \
    fakeroot \
    flashrom \
    g++ \
    gawk \
    gcc \
    git \
    libbz2-dev \
    liblzma-dev \
    liblzo2-dev \
    libncurses-dev \
    libssl-dev \
    libz-dev \
    lzop \
    mtd-utils \
    openocd \
    p7zip-full \
    picocom \
    pkg-config \
    python3 \
    python3-dev \
    python3-pip \
    python3-serial \
    python3-venv \
    qemu-user-static \
    rsync \
    squashfs-tools \
    sudo \
    tar \
    tftpd-hpa \
    u-boot-tools \
    unzip \
    wget \
    xxd \
    xz-utils \
    zlib1g-dev \
    && rm -rf /var/lib/apt/lists/*

# Install Rust toolchain (for Binwalk v3)
RUN curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y --no-modify-path

# Build and install Binwalk v3 (native ARM64)
RUN git clone --depth 1 https://github.com/ReFirmLabs/binwalk.git /tmp/binwalk && \
    cargo build --release --manifest-path /tmp/binwalk/Cargo.toml && \
    install -m 0755 /tmp/binwalk/target/release/binwalk /usr/local/bin/binwalk && \
    rm -rf /tmp/binwalk

# Build and install maintained onekey-sec/sasquatch (ARM64 compatible)
RUN apt-get update && apt-get install -y --no-install-recommends liblz4-dev libzstd-dev && rm -rf /var/lib/apt/lists/* && \
    git clone --depth 1 https://github.com/onekey-sec/sasquatch.git /tmp/sasquatch && \
    make -C /tmp/sasquatch/squashfs-tools -j"$(nproc)" && \
    install -m 0755 /tmp/sasquatch/squashfs-tools/sasquatch /usr/local/bin/sasquatch && \
    rm -rf /tmp/sasquatch

# Install Python-based extractors (jefferson for JFFS2, ubi_reader for UBI/UBIFS) in isolated venv
RUN python3 -m venv /opt/fwtools && \
    /opt/fwtools/bin/pip install --no-cache-dir --upgrade pip && \
    /opt/fwtools/bin/pip install --no-cache-dir \
        git+https://github.com/sviehb/jefferson.git \
        git+https://github.com/onekey-sec/ubi_reader.git && \
    ln -s /opt/fwtools/bin/jefferson /usr/local/bin/jefferson && \
    ln -s /opt/fwtools/bin/ubireader_extract_files /usr/local/bin/ubireader_extract_files && \
    ln -s /opt/fwtools/bin/ubireader_extract_images /usr/local/bin/ubireader_extract_images && \
    ln -s /opt/fwtools/bin/ubireader_display_info /usr/local/bin/ubireader_display_info

WORKDIR /workspace
CMD ["/bin/bash"]
