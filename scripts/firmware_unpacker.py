#!/usr/bin/env python3
"""
Tilgin HG1332 16 MB NOR Flash & Firmware Unpacker.
Splits a full 16 MB dump into verified MTD partitions, detects SquashFS 2.2
and U-Boot uImage headers, and extracts payloads into extracted/.
"""
import argparse
import os
import shutil
import struct
import subprocess
import sys

FULL_FLASH_SIZE = 0x01000000  # 16 MiB

MTD_LAYOUT = [
    ("00_U-Boot",       0x000000, 0x020000),
    ("01_U-Boot-cont",  0x020000, 0x020000),
    ("02_Environment",  0x040000, 0x020000),
    ("03_Environment2", 0x060000, 0x020000),
    ("04_Config-A",     0x080000, 0x020000),
    ("05_Config-B",     0x0A0000, 0x020000),
    ("06_Config-C",     0x0C0000, 0x020000),
    ("07_Misc-A",       0x0E0000, 0x020000),
    ("08_Log",          0x100000, 0x020000),
    ("gap_unmapped",    0x120000, 0x060000),
    ("09_rootfs",       0x180000, 0x680000),
    ("10_appfs",        0x800000, 0x800000),
]

UIMAGE_MAGIC = 0x27051956
SQUASHFS_MAGICS = (b"hsqs", b"sqsh", b"sqlz")


def extract_squashfs(img_path: str, out_dir: str) -> None:
    if os.path.exists(out_dir):
        shutil.rmtree(out_dir)
    target_path = img_path
    tmp_path = None
    with open(img_path, "rb") as rf:
        head = rf.read(4)
    if head == b"sqlz":
        tmp_path = img_path + ".sqsh.tmp"
        with open(img_path, "rb") as rf, open(tmp_path, "wb") as wf:
            wf.write(b"sqsh")
            shutil.copyfileobj(rf.seek(4) and rf, wf) if False else wf.write(rf.read()[4:])
        target_path = tmp_path

    try:
        for tool in ("sasquatch", "unsquashfs"):
            if shutil.which(tool):
                res = subprocess.run([tool, "-d", out_dir, target_path], capture_output=True, text=True)
                if res.returncode == 0:
                    print(f"  [+] Extracted SquashFS via {tool} -> {out_dir}")
                    return
                print(f"  [!] {tool} failed: {res.stderr.strip()[:200]}")
        print("  [!] No SquashFS extractor succeeded (run inside Docker container with sasquatch).", file=sys.stderr)
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Unpack Tilgin HG1332 16MB NOR flash dump")
    parser.add_argument("dump", help="Path to 16 MB NOR flash dump (.bin)")
    parser.add_argument("--out-dir", default="extracted/hg1332_unpacked", help="Output directory")
    args = parser.parse_args()

    if not os.path.isfile(args.dump):
        print(f"ERROR: File not found: {args.dump}", file=sys.stderr)
        return 1

    size = os.path.getsize(args.dump)
    if size != FULL_FLASH_SIZE:
        print(f"WARNING: Expected 16 MiB ({FULL_FLASH_SIZE} B), got {size} B.", file=sys.stderr)

    part_dir = os.path.join(args.out_dir, "partitions")
    os.makedirs(part_dir, exist_ok=True)

    with open(args.dump, "rb") as f:
        blob = f.read()

    for name, off, length in MTD_LAYOUT:
        if off >= len(blob):
            continue
        chunk = blob[off : off + length]
        p_path = os.path.join(part_dir, f"{name}.bin")
        with open(p_path, "wb") as pf:
            pf.write(chunk)

        magic4 = chunk[:4]
        tag = ""
        if magic4 in SQUASHFS_MAGICS:
            tag = f" [SquashFS magic={magic4!r}]"
            extract_squashfs(p_path, os.path.join(args.out_dir, f"{name}_fs"))
        elif len(chunk) >= 64 and struct.unpack(">I", magic4)[0] == UIMAGE_MAGIC:
            ih_size = struct.unpack(">I", chunk[12:16])[0]
            tag = f" [U-Boot uImage, data_size={ih_size}]"
        elif set(chunk[:4096]) == {0xFF}:
            tag = " [Empty 0xFF]"

        print(f"[*] 0x{off:06x}..0x{off+len(chunk):06x} ({len(chunk):7d} B) -> {p_path}{tag}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
