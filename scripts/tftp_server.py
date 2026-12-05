#!/usr/bin/env python3
"""
Lightweight RFC 1350 / RFC 2348 (blksize) Read-Only TFTP Server for U-Boot RAM boot.
Run with sudo on macOS to bind UDP port 69:
  sudo python3 scripts/tftp_server.py --dir output --bind 10.10.10.3
"""
import argparse
import os
import socket
import struct
import sys
import threading

OPCODE_RRQ = 1
OPCODE_DATA = 3
OPCODE_ACK = 4
OPCODE_ERROR = 5
OPCODE_OACK = 6


def serve_file(client_addr: tuple[str, int], filepath: str, blksize: int, bind_ip: str) -> None:
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((bind_ip, 0))
    sock.settimeout(0.5)
    try:
        file_size = os.path.getsize(filepath)
        if blksize != 512:
            opts = b"blksize\x00" + str(blksize).encode() + b"\x00"
            sock.sendto(struct.pack("!H", OPCODE_OACK) + opts, client_addr)
            data, _ = sock.recvfrom(512)
            op, ack_blk = struct.unpack("!HH", data[:4])
            if op != OPCODE_ACK or ack_blk != 0:
                return

        with open(filepath, "rb") as f:
            block = 1
            sent = 0
            while True:
                chunk = f.read(blksize)
                pkt = struct.pack("!HH", OPCODE_DATA, block & 0xFFFF) + chunk
                acked = False
                for _ in range(20):
                    sock.sendto(pkt, client_addr)
                    while True:
                        try:
                            ack, _ = sock.recvfrom(512)
                            if len(ack) < 4:
                                continue
                            op, ack_blk = struct.unpack("!HH", ack[:4])
                            if op == OPCODE_ACK and ack_blk == (block & 0xFFFF):
                                acked = True
                                break
                        except socket.timeout:
                            break
                    if acked:
                        break
                if not acked:
                    print(f"\n[!] TFTP timeout at block {block}", file=sys.stderr)
                    return

                sent += len(chunk)
                if block % 256 == 0 or len(chunk) < blksize:
                    sys.stdout.write(f"\r[*] Sent {sent}/{file_size} bytes ({sent*100/max(1,file_size):.1f}%)")
                    sys.stdout.flush()
                if len(chunk) < blksize:
                    break
                block += 1
        print(f"\n[+] Transfer complete: {os.path.basename(filepath)}")
    finally:
        sock.close()


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only TFTP server for U-Boot RAM boot")
    parser.add_argument("--dir", default="output", help="Directory to serve files from")
    parser.add_argument("--bind", default="0.0.0.0", help="Bind IP address")
    parser.add_argument("--port", type=int, default=69, help="UDP port (default: 69)")
    args = parser.parse_args()

    root = os.path.abspath(args.dir)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((args.bind, args.port))
    print(f"[*] TFTP server listening on {args.bind}:{args.port} serving {root}")

    try:
        while True:
            data, addr = sock.recvfrom(1024)
            if len(data) < 4:
                continue
            op = struct.unpack("!H", data[:2])[0]
            if op != OPCODE_RRQ:
                continue
            parts = data[2:].split(b"\x00")
            filename = os.path.basename(parts[0].decode("ascii", errors="ignore"))
            blksize = 512
            for i in range(2, len(parts) - 1):
                if parts[i].lower() == b"blksize":
                    try:
                        blksize = min(1468, max(512, int(parts[i + 1])))
                    except ValueError:
                        pass
            target = os.path.join(root, filename)
            print(f"[*] RRQ from {addr[0]}:{addr[1]} -> {filename} (blksize={blksize})")
            if not os.path.isfile(target):
                err = struct.pack("!HH", OPCODE_ERROR, 1) + b"File not found\x00"
                sock.sendto(err, addr)
                print(f"[!] File not found: {target}")
                continue
            threading.Thread(
                target=serve_file, args=(addr, target, blksize, args.bind), daemon=True
            ).start()
    except KeyboardInterrupt:
        print("\n[*] Stopping TFTP server.")
    finally:
        sock.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
