#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""wait_port.py: 后台轮询目标端口，通了就打印 UP 并退出"""
import socket, sys, time

HOST = "110.42.47.164"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 32034
MAX = int(sys.argv[2]) if len(sys.argv) > 2 else 120  # 次数

for i in range(MAX):
    s = socket.socket()
    s.settimeout(6)
    r = s.connect_ex((HOST, PORT))
    s.close()
    ts = time.strftime("%H:%M:%S")
    if r == 0:
        print(f"{ts} UP {HOST}:{PORT}", flush=True)
        sys.exit(0)
    print(f"{ts} down rc={r} ({i+1}/{MAX})", flush=True)
    time.sleep(20)
print("TIMEOUT still down", flush=True)
