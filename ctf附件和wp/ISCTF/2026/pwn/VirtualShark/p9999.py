#!/usr/bin/env python3
"""p9999.py -- interactive probe of the pwn service on 124.220.156.143:9999."""
import socket, sys, time

HOST, PORT = "124.220.156.143", 9999


def talk(payloads, wait=2.0, label=""):
    print("=" * 70)
    print("CASE %s" % label)
    try:
        s = socket.socket()
        s.settimeout(8)
        s.connect((HOST, PORT))
        s.settimeout(wait)
        try:
            b = s.recv(4096)
            print("  banner/early recv: %r" % b[:400])
        except socket.timeout:
            print("  (no initial banner within %.1fs)" % wait)
        for p in payloads:
            print("  >> %r" % (p[:120] if len(p) > 120 else p))
            s.sendall(p)
            time.sleep(0.4)
            try:
                b = s.recv(8192)
                print("  << %r" % (b[:600] if len(b) > 600 else b))
            except socket.timeout:
                print("  << (timeout, no data)")
        s.close()
    except Exception as e:
        print("  CONNECT ERR %s: %s" % (type(e).__name__, e))


# 1. plain connect, wait
talk([], wait=6.0, label="connect+wait6s silent")

# 2. newline
talk([b"\n"], wait=3.0, label="send newline")

# 3. many newlines
talk([b"\n" * 10], wait=3.0, label="10 newlines")

# 4. HTTP-ish
talk([b"GET / HTTP/1.1\r\nHost: x\r\n\r\n"], wait=3.0, label="HTTP GET")

# 5. seed as decimal + hex, several framings
for seedstr in [b"1369949137", b"0x51A7C3D1", b"51A7C3D1", b"51a7c3d1"]:
    talk([seedstr + b"\n"], wait=3.0, label="seed %r" % seedstr)

# 6. raw 4-byte LE/BE seed
import struct
for raw, nm in [(struct.pack("<I", 0x51A7C3D1), "LE"), (struct.pack(">I", 0x51A7C3D1), "BE")]:
    talk([raw], wait=3.0, label="raw seed %s" % nm)

# 7. token
talk([b"8FKiEuddRX_06hBAziLRSA\n"], wait=3.0, label="pcap token")
talk([b"/api/chunk/8FKiEuddRX_06hBAziLRSA/0\n"], wait=3.0, label="chunk path")
