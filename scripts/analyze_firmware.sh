#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <firmware_or_dump.bin>" >&2
  exit 1
fi

INPUT="$1"
if [[ ! -f "$INPUT" ]]; then
  echo "ERROR: File not found: $INPUT" >&2
  exit 1
fi

BASENAME="$(basename "$INPUT")"
OUT_DIR="/workspace/extracted/${BASENAME%.*}"
mkdir -p "$OUT_DIR"

echo "[1/3] File info & size:"
ls -lh "$INPUT"
file "$INPUT" || true

echo "[2/3] Running Binwalk v3 signature scan..."
binwalk -l "${OUT_DIR}/binwalk_report.json" "$INPUT" | tee "${OUT_DIR}/binwalk_scan.txt"

echo "[3/3] Extracting payloads into ${OUT_DIR}..."
binwalk -e -M -C "$OUT_DIR" "$INPUT" || true

echo "Done. Review ${OUT_DIR}/binwalk_scan.txt and ${OUT_DIR}/binwalk_report.json"
