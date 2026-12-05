#!/usr/bin/env python3
"""
PySerial U-Boot Console Tool for Tilgin HG1332 (Lantiq Twinpass/Danube).
- Auto-interrupts 'Hit any key to stop autoboot'
- Enforces safety guard against destructive flash/env write commands
- Logs all console traffic to dumps/
"""
import argparse
import datetime
import os
import re
import sys
import time
import serial

BLOCKED_PREFIXES = (
    "erase",
    "cp.b",
    "cp.w",
    "cp.l",
    "protect off",
    "nand write",
    "nand erase",
    "sf write",
    "sf erase",
    "saveenv",
    "mw.b",
    "mw.w",
    "mw.l",
)


def is_safe_command(cmd: str) -> bool:
    norm = " ".join(cmd.strip().lower().split())
    for bad in BLOCKED_PREFIXES:
        if norm == bad or norm.startswith(bad + " "):
            return False
    return True


def wait_for_uboot_prompt(ser: serial.Serial, log_f, timeout: float = 45.0, prompt_re: str = r"(?:=>|TWINPASS #)\s*$") -> bool:
    buf = ""
    start = time.time()
    print("[*] Waiting for U-Boot autoboot banner (power-cycle router now)...")
    while time.time() - start < timeout:
        # Proactively send Ctrl+C, space, CR, LF every 30ms for 1-second autoboot window
        ser.write(b"\x03 \r\n")
        ser.flush()
        chunk = ser.read(1024)
        if chunk:
            text = chunk.replace(b"\x00", b"").decode("utf-8", errors="replace")
            log_f.write(chunk)
            log_f.flush()
            sys.stdout.write(text)
            sys.stdout.flush()
            buf = (buf + text)[-2048:]

            if re.search(prompt_re, buf):
                print("\n[+] U-Boot prompt detected!")
                return True
        time.sleep(0.05)
    return False


def run_command(ser: serial.Serial, log_f, cmd: str, idle_timeout: float = 1.5, max_timeout: float = 20.0) -> str:
    if not is_safe_command(cmd):
        raise PermissionError(f"SAFETY GUARD: Blocked potentially destructive command: '{cmd}'")

    ser.reset_input_buffer()
    ser.write((cmd.strip() + "\r\n").encode("ascii"))
    ser.flush()

    out = []
    start = time.time()
    last_rx = start
    while time.time() - start < max_timeout:
        chunk = ser.read(2048)
        if chunk:
            last_rx = time.time()
            log_f.write(chunk)
            log_f.flush()
            text = chunk.replace(b"\x00", b"").decode("utf-8", errors="replace")
            sys.stdout.write(text)
            sys.stdout.flush()
            out.append(text)
            joined = "".join(out)[-256:]
            if re.search(r"(?:=>|TWINPASS #)\s*$", joined):
                break
        else:
            if time.time() - last_rx > idle_timeout and out:
                break
            time.sleep(0.05)
    return "".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description="Safe PySerial U-Boot console tool for HG1332")
    parser.add_argument("--port", default="/dev/cu.usbserial-1430", help="Serial port")
    parser.add_argument("--baud", type=int, default=115200, help="Baud rate (default: 115200)")
    parser.add_argument("--no-wait-boot", action="store_true", help="Skip waiting for autoboot; assume already at U-Boot prompt")
    parser.add_argument("--cmd", action="append", default=[], help="Command to execute (can be repeated)")
    parser.add_argument("--timeout", type=float, default=45.0, help="Boot wait timeout in seconds")
    args = parser.parse_args()

    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    script_dir = os.path.dirname(os.path.abspath(__file__))
    dumps_dir = os.path.join(os.path.dirname(script_dir), "dumps")
    os.makedirs(dumps_dir, exist_ok=True)
    log_path = os.path.join(dumps_dir, f"uboot_session_{ts}.log")

    ser = serial.Serial(args.port, args.baud, timeout=0.03)
    try:
        with open(log_path, "wb") as log_f:
            if not args.no_wait_boot:
                if not wait_for_uboot_prompt(ser, log_f, timeout=args.timeout):
                    print("\n[!] Timed out waiting for U-Boot prompt.", file=sys.stderr)
                    return 2
            else:
                ser.write(b"\r\n")
                ser.flush()
                time.sleep(0.2)

            cmds = args.cmd if args.cmd else ["version", "bdinfo", "flinfo", "printenv", "help"]
            for c in cmds:
                print(f"\n[*] >>> Running: {c}")
                run_command(ser, log_f, c)
    finally:
        ser.close()

    print(f"\n[*] Session saved to: {log_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
