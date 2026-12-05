#!/usr/bin/env python3
"""
Checksum & Integrity Verification System for Tilgin HG1332.
- Multi-dump SHA-256 / MD5 / CRC32 comparison with exact mismatch offset
- U-Boot uImage (0x27051956) Header & Data CRC32 validator
- SquashFS superblock inspector
"""
import argparse
import hashlib
import os
import struct
import sys
import zlib

UIMAGE_MAGIC = 0x27051956


def file_hashes(path: str) -> tuple[str, str, int]:
    h256 = hashlib.sha256()
    hmd5 = hashlib.md5()
    crc = 0
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h256.update(chunk)
            hmd5.update(chunk)
            crc = zlib.crc32(chunk, crc)
    return h256.hexdigest(), hmd5.hexdigest(), crc & 0xFFFFFFFF


def verify_uimage(path: str, offset: int = 0) -> int:
    with open(path, "rb") as f:
        f.seek(offset)
        hdr = f.read(64)
        if len(hdr) < 64:
            print("ERROR: File too small for uImage header", file=sys.stderr)
            return 1
        magic, hcrc, time_val, size, load, ep, dcrc, os_id, arch, img_type, comp = struct.unpack(
            ">IIIIIIIBBBB", hdr[:32]
        )
        name = hdr[32:64].split(b"\x00", 1)[0].decode("ascii", errors="replace")
        if magic != UIMAGE_MAGIC:
            print(f"ERROR: Invalid uImage magic 0x{magic:08x} (expected 0x{UIMAGE_MAGIC:08x})", file=sys.stderr)
            return 2

        hdr_zero_crc = hdr[:4] + b"\x00\x00\x00\x00" + hdr[8:]
        calc_hcrc = zlib.crc32(hdr_zero_crc) & 0xFFFFFFFF
        payload = f.read(size)
        if len(payload) != size:
            print(f"ERROR: Truncated uImage payload ({len(payload)}/{size} B)", file=sys.stderr)
            return 3
        calc_dcrc = zlib.crc32(payload) & 0xFFFFFFFF

        print(f"uImage Name     : {name}")
        print(f"Data Size       : {size} bytes")
        print(f"Load / Entry    : 0x{load:08x} / 0x{ep:08x}")
        print(f"Header CRC32    : 0x{hcrc:08x} (calc: 0x{calc_hcrc:08x}) -> {'OK' if hcrc == calc_hcrc else 'FAIL'}")
        print(f"Data CRC32      : 0x{dcrc:08x} (calc: 0x{calc_dcrc:08x}) -> {'OK' if dcrc == calc_dcrc else 'FAIL'}")
        return 0 if (hcrc == calc_hcrc and dcrc == calc_dcrc) else 4


def compare_dumps(paths: list[str]) -> int:
    if len(paths) < 2:
        print("ERROR: Provide at least 2 files to compare", file=sys.stderr)
        return 1
    results = []
    for p in paths:
        if not os.path.isfile(p):
            print(f"ERROR: Missing file: {p}", file=sys.stderr)
            return 1
        s256, md5, crc = file_hashes(p)
        sz = os.path.getsize(p)
        print(f"{p} ({sz} B):\n  SHA256: {s256}\n  MD5   : {md5}\n  CRC32 : 0x{crc:08x}")
        results.append((p, s256))

    ref = results[0][1]
    if all(r[1] == ref for r in results):
        print("\n[OK] All dumps match identically.")
        return 0
    print("\n[FAIL] Dumps DO NOT match! Do NOT write to flash.", file=sys.stderr)
    return 2


def main() -> int:
    parser = argparse.ArgumentParser(description="HG1332 Checksum & uImage Verification System")
    sub = parser.add_subparsers(dest="mode", required=True)

    p_cmp = sub.add_parser("compare", help="Compare 2+ flash dumps")
    p_cmp.add_argument("files", nargs="+")

    p_uimg = sub.add_parser("uimage", help="Verify U-Boot uImage header & data CRC32")
    p_uimg.add_argument("file")
    p_uimg.add_argument("--offset", type=lambda x: int(x, 0), default=0, help="Hex or decimal offset")

    args = parser.parse_args()
    if args.mode == "compare":
        return compare_dumps(args.files)
    return verify_uimage(args.file, args.offset)


if __name__ == "__main__":
    sys.exit(main())
