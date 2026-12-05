#!/usr/bin/env python3
"""
Read-only NOR Flash Dumper via U-Boot 'md.l' over PySerial for Tilgin HG1332.
Verified Flash: 16 MB CFI Parallel NOR @ 0xB0000000 (128x128KB sectors).
Supports full 16 MB dump, single MTD partition dump, and --resume.
"""
import argparse
import os
import re
import struct
import sys
import time
import serial

# Verified from UART bootlog (uart_boot_20261203_023657.clean.txt)
FLASH_BASE = 0xB0000000
FLASH_SIZE = 0x01000000  # 16 MiB

PARTITIONS = {
    "U-Boot":       (0xB0000000, 0x00020000),
    "U-Boot-cont":  (0xB0020000, 0x00020000),
    "Environment":  (0xB0040000, 0x00020000),
    "Environment2": (0xB0060000, 0x00020000),
    "Config-A":     (0xB0080000, 0x00020000),
    "Config-B":     (0xB00A0000, 0x00020000),
    "Config-C":     (0xB00C0000, 0x00020000),
    "Misc-A":       (0xB00E0000, 0x00020000),
    "Log":          (0xB0100000, 0x00020000),
    "gap":          (0xB0120000, 0x00060000),
    "rootfs":       (0xB0180000, 0x00680000),
    "appfs":        (0xB0800000, 0x00800000),
    "full":         (FLASH_BASE, FLASH_SIZE),
}

MD_LINE_RE = re.compile(
    r"^([0-9a-fA-F]{8}):\s+([0-9a-fA-F]{8})\s+([0-9a-fA-F]{8})\s+([0-9a-fA-F]{8})\s+([0-9a-fA-F]{8})\s+"
)


def dump_chunk(ser: serial.Serial, addr: int, words: int, endian: str) -> bytes:
    ser.reset_input_buffer()
    cmd = f"md.l {addr:08x} {words:x}\r\n"
    ser.write(cmd.encode("ascii"))
    ser.flush()

    expected_bytes = words * 4
    collected = bytearray()
    cur_addr = addr
    buf = ""
    deadline = time.time() + max(5.0, words / 64.0)

    while time.time() < deadline:
        chunk = ser.read(4096)
        if chunk:
            buf += chunk.replace(b"\x00", b"").decode("ascii", errors="ignore")
            while "\n" in buf:
                line, buf = buf.split("\n", 1)
                m = MD_LINE_RE.match(line.strip())
                if m:
                    line_addr = int(m.group(1), 16)
                    if line_addr != cur_addr:
                        raise ValueError(f"Address mismatch: expected {cur_addr:08x}, got {line_addr:08x}")
                    vals = [int(m.group(i), 16) for i in range(2, 6)]
                    fmt = ">4I" if endian == "big" else "<4I"
                    collected.extend(struct.pack(fmt, *vals))
                    cur_addr += 16
            if len(collected) >= expected_bytes and ("=>" in buf or "TWINPASS #" in buf):
                break
        else:
            if len(collected) >= expected_bytes and ("=>" in buf or "TWINPASS #" in buf):
                break
            time.sleep(0.01)

    if len(collected) != expected_bytes:
        raise TimeoutError(f"Incomplete chunk @ {addr:08x}: got {len(collected)}/{expected_bytes} bytes")
    return bytes(collected)


def main() -> int:
    parser = argparse.ArgumentParser(description="Safe U-Boot md.l NOR flash dumper for HG1332")
    parser.add_argument("--port", default="/dev/cu.usbserial-1430")
    parser.add_argument("--baud", type=int, default=115200)
    parser.add_argument("--part", choices=list(PARTITIONS.keys()), default="full", help="Partition to dump")
    parser.add_argument("--addr", help="Custom hex start address (overrides --part)")
    parser.add_argument("--size", help="Custom hex size in bytes (overrides --part)")
    parser.add_argument("--chunk-bytes", type=int, default=4096, help="Bytes per md.l command (multiple of 16, default 4096)")
    parser.add_argument("--endian", choices=["big", "little"], default="big", help="MIPS big-endian default")
    parser.add_argument("--resume", action="store_true", help="Resume from existing output file size")
    parser.add_argument("--out", required=True, help="Output .bin path")
    args = parser.parse_args()

    if args.addr and args.size:
        start_addr = int(args.addr, 16)
        total_size = int(args.size, 16)
    else:
        start_addr, total_size = PARTITIONS[args.part]

    if args.chunk_bytes % 16 != 0:
        print("ERROR: --chunk-bytes must be a multiple of 16", file=sys.stderr)
        return 1

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    offset = 0
    mode = "wb"
    if args.resume and os.path.exists(args.out):
        existing = os.path.getsize(args.out)
        if existing % 16 != 0:
            print("ERROR: Existing file size is not 16-byte aligned; cannot resume safely.", file=sys.stderr)
            return 1
        offset = existing
        mode = "ab"
        print(f"[*] Resuming from offset 0x{offset:08x} ({offset} bytes)")

    ser = serial.Serial(args.port, args.baud, timeout=0.1)
    try:
        ser.write(b"\x03")
        ser.flush()
        time.sleep(0.2)
        ser.reset_input_buffer()

        t0 = time.time()
        with open(args.out, mode) as f:
            while offset < total_size:
                cur_chunk = min(args.chunk_bytes, total_size - offset)
                words = cur_chunk // 4
                for attempt in range(1, 11):
                    try:
                        data = dump_chunk(ser, start_addr + offset, words, args.endian)
                        f.write(data)
                        f.flush()
                        break
                    except Exception as e:
                        print(f"\n[!] Retry {attempt}/10 at 0x{start_addr + offset:08x}: {e}", file=sys.stderr)
                        ser.write(b"\x03")
                        ser.flush()
                        # Drain any leftover serial output until line is quiet
                        quiet_start = time.time()
                        while time.time() - quiet_start < 1.5:
                            leftover = ser.read(4096)
                            if leftover:
                                quiet_start = time.time()
                            else:
                                time.sleep(0.05)
                        ser.reset_input_buffer()
                else:
                    print("\n[!] Aborting after 10 failed retries.", file=sys.stderr)
                    return 2

                offset += cur_chunk
                elapsed = max(0.1, time.time() - t0)
                pct = (offset / total_size) * 100.0
                sys.stdout.write(f"\r[*] Progress: {offset}/{total_size} bytes ({pct:.2f}%) - {offset/elapsed:.0f} B/s")
                sys.stdout.flush()
    finally:
        ser.close()

    print(f"\n[+] Dump complete: {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
