#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 3 ]]; then
  echo "Usage: $0 <dump1.bin> <dump2.bin> <dump3.bin>" >&2
  exit 1
fi

D1="$1"
D2="$2"
D3="$3"

for f in "$D1" "$D2" "$D3"; do
  if [[ ! -f "$f" ]]; then
    echo "ERROR: File not found: $f" >&2
    exit 1
  fi
  if [[ ! -s "$f" ]]; then
    echo "ERROR: File is empty (0 bytes): $f" >&2
    exit 1
  fi
done

hash_cmd() {
  if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$1" | awk '{print $1}'
  else
    shasum -a 256 "$1" | awk '{print $1}'
  fi
}

H1="$(hash_cmd "$D1")"
H2="$(hash_cmd "$D2")"
H3="$(hash_cmd "$D3")"

echo "SHA-256 ($D1): $H1"
echo "SHA-256 ($D2): $H2"
echo "SHA-256 ($D3): $H3"

if [[ "$H1" != "$H2" || "$H2" != "$H3" ]]; then
  echo "FAIL: Flash dumps DO NOT MATCH! Check clip/wiring/voltage and re-read before any write." >&2
  exit 2
fi

# Sanity check: ensure dump is not all 0x00 or all 0xFF
python3 - "$D1" <<'PY'
import sys
path = sys.argv[1]
with open(path, "rb") as f:
    sample = f.read(1024 * 1024)
unique_bytes = set(sample)
if unique_bytes == {0x00} or unique_bytes == {0xFF}:
    print("FAIL: Dump appears to be all 0x00 or 0xFF (bad read / empty chip).", file=sys.stderr)
    sys.exit(3)
print(f"OK: Non-trivial data verified ({len(unique_bytes)} distinct byte values in first MiB).")
PY

echo "SUCCESS: All 3 flash dumps are identical and valid. Safe to proceed with offline analysis."
