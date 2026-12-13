#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ps.py: 扫 110.42.47.164 端口，找其它题/源码泄露"""
import socket, concurrent.futures as cf, sys

HOST = "110.42.47.164"
ports = list(range(1, 10000))


def chk(p):
    s = socket.socket()
    s.settimeout(0.7)
    try:
        if s.connect_ex((HOST, p)) == 0:
            return p
    except Exception:
        pass
    finally:
        s.close()
    return None


open_ports = []
with cf.ThreadPoolExecutor(max_workers=400) as ex:
    for r in ex.map(chk, ports):
        if r:
            open_ports.append(r)
            print("OPEN", r, flush=True)
print("DONE", sorted(open_ports))
