#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 5 ]]; then
  echo "Usage: $0 <squashfs-root-dir> <out.squashfs> <comp:gzip|lzma|xz> <block_size_bytes> <max_partition_bytes>" >&2
  exit 1
fi

ROOT_DIR="$1"
OUT_FILE="$2"
COMP="$3"
BLOCK_SIZE="$4"
MAX_BYTES="$5"

if [[ ! -d "$ROOT_DIR" ]]; then
  echo "ERROR: Directory not found: $ROOT_DIR" >&2
  exit 1
fi

mksquashfs "$ROOT_DIR" "$OUT_FILE" -comp "$COMP" -b "$BLOCK_SIZE" -noappend

ACTUAL_SIZE=$(stat -c%s "$OUT_FILE" 2>/dev/null || stat -f%z "$OUT_FILE")
echo "Repacked SquashFS size: ${ACTUAL_SIZE} bytes (max allowed: ${MAX_BYTES} bytes)"

if (( ACTUAL_SIZE > MAX_BYTES )); then
  echo "ERROR: Repacked SquashFS (${ACTUAL_SIZE} B) exceeds partition limit (${MAX_BYTES} B)!" >&2
  rm -f "$OUT_FILE"
  exit 2
fi

echo "OK: Image fits within partition bounds."
