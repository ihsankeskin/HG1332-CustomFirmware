#!/usr/bin/env python3
"""
UART serial console logger for Tilgin HG1332 bring-up.
Logs raw and timestamped lines to dumps/ without sending unsolicited writes.
"""
import argparse
import datetime
import os
import sys
import time
import serial


def main() -> int:
    parser = argparse.ArgumentParser(description="Capture UART boot & console logs")
    parser.add_argument("--port", default="/dev/cu.usbserial-1430", help="Serial device path")
    parser.add_argument("--baud", type=int, default=115200, help="Baud rate (default: 115200)")
    parser.add_argument("--duration", type=int, default=60, help="Capture duration in seconds (0 = until Ctrl+C)")
    parser.add_argument("--out", default="", help="Output log file path")
    args = parser.parse_args()

    if not args.out:
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        script_dir = os.path.dirname(os.path.abspath(__file__))
        dumps_dir = os.path.join(os.path.dirname(script_dir), "dumps")
        os.makedirs(dumps_dir, exist_ok=True)
        args.out = os.path.join(dumps_dir, f"uart_boot_{ts}.log")

    print(f"[*] Opening {args.port} @ {args.baud} 8N1...")
    print(f"[*] Logging to {args.out}")
    if args.duration > 0:
        print(f"[*] Capture window: {args.duration}s (power-cycle the router now)")

    try:
        ser = serial.Serial(args.port, args.baud, timeout=0.2)
    except serial.SerialException as e:
        print(f"[!] Failed to open {args.port}: {e}", file=sys.stderr)
        return 1

    start = time.time()
    bytes_read = 0
    try:
        with open(args.out, "wb") as f:
            while True:
                if args.duration > 0 and (time.time() - start) >= args.duration:
                    break
                data = ser.read(4096)
                if data:
                    bytes_read += len(data)
                    f.write(data)
                    f.flush()
                    sys.stdout.buffer.write(data)
                    sys.stdout.buffer.flush()
    except KeyboardInterrupt:
        pass
    finally:
        ser.close()

    print(f"\n[*] Capture finished. Total bytes: {bytes_read}. Saved: {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
