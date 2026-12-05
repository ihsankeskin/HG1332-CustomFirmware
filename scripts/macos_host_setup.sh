#!/usr/bin/env bash
set -euo pipefail

echo "=== HG1332-CustomFirmware macOS (M4 ARM64) Host Setup ==="

if ! command -v brew >/dev/null 2>&1; then
  echo "ERROR: Homebrew is required. Install from https://brew.sh" >&2
  exit 1
fi

echo "[1/3] Checking Container Runtime (Docker / OrbStack / Colima)..."
if command -v docker >/dev/null 2>&1; then
  echo "  Found: $(docker --version)"
else
  echo "  Docker CLI not found in PATH."
  echo "  Recommended for Apple Silicon M4: OrbStack (brew install --cask orbstack) or Docker Desktop (brew install --cask docker)"
fi

echo "[2/3] Installing macOS USB hardware tools (picocom, flashrom)..."
brew install picocom flashrom

echo "[3/3] Checking installed tools:"
command -v picocom && picocom --help | head -n 1 || true
command -v flashrom && flashrom --version | head -n 2 || true

echo "Setup complete. Note: Connect USB-UART / SPI programmers directly on macOS host, then analyze dumps inside Docker."
