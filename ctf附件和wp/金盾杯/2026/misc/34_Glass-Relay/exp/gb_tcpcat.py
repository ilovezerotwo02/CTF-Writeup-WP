#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TCP seq is bogus (always 1) -> just concatenate payloads in arrival order
per stream. That recovers the real byte stream."""
import struct
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
PCAP = Path(r"D:\桌面\jdxab\misc\103_Glass-Relay\work\incident.pcapng")


def parse_pcapng(path):
    data = path.read_bytes()
    off, n = 0, len(data)
    ifaces, pkts = [], []
    while off + 8 <= n:
        btype, blen = struct.unpack_from("<II", data, off)
        if blen < 12 or off + blen > n:
            break
        body = data[off + 8:off + blen - 4]
        if btype == 1:
            ifaces.append(struct.unpack_from("<H", body, 0)[0])
        elif btype == 6:
            ifid, tsh, tsl, caplen, _o = struct.unpack_from("<IIIII", body, 0)
            pkts.append((ifid, (tsh << 32) | tsl, body[20:20 + caplen]))
        off += blen
    return ifaces, pkts


def main():
    ifaces, pkts = parse_pcapng(PCAP)
    tcp = defaultdict(list)
    for ifid, ts, pkt in pkts:
        if ifid >= len(ifaces) or ifaces[ifid] != 127:
            continue
        _v, _p, rlen = struct.unpack_from("<BBH", pkt, 0)
        p = pkt[rlen:]
        if len(p) < 24:
            continue
        fc = struct.unpack_from("<H", p, 0)[0]
        if (fc >> 2) & 0x3 != 2:
            continue
        subtype = (fc >> 4) & 0xF
        to_ds = (fc >> 8) & 1
        from_ds = (fc >> 9) & 1
        hlen = 24 + (2 if subtype & 0x8 else 0) + (6 if to_ds and from_ds else 0)
        body = p[hlen:]
        if len(body) < 8 or body[:3] != b"\xaa\xaa\x03":
            continue
        if struct.unpack_from(">H", body, 6)[0] != 0x0800:
            continue
        ip = body[8:]
        if len(ip) < 20 or ip[9] != 6:
            continue
        ihl = (ip[0] & 0xF) * 4
        src = ".".join(str(b) for b in ip[12:16])
        dst = ".".join(str(b) for b in ip[16:20])
        sport, dport = struct.unpack_from(">HH", ip, ihl)
        tot = struct.unpack_from(">H", ip, ihl + 2)[0]
        doff = (ip[ihl + 12] >> 4) * 4
        payload = ip[ihl + doff:ihl + tot]
        key = tuple(sorted([(src, sport), (dst, dport)]))
        d = ((src, sport), (dst, dport))
        tcp[key].append((ts, d, payload, ifid))

    print(f"[*] {len(tcp)} TCP streams")
    ranked = sorted(tcp.items(), key=lambda kv: -sum(len(x[2]) for x in kv[1]))
    for key, segs in ranked[:6]:
        tot = sum(len(x[2]) for x in segs)
        print(f"   {key}: {len(segs)} segs {tot} bytes")

    key, segs = ranked[0]
    print(f"\n[*] main stream {key}")
    # split by direction, arrival order (packets already in file order)
    for direction in sorted(set(x[1] for x in segs)):
        buf = b"".join(x[2] for x in segs if x[1] == direction)
        name = f"s_{direction[0][0].replace('.','_')}_{direction[0][1]}.bin"
        (HERE / name).write_bytes(buf)
        print(f"   {direction}: {len(buf)} bytes -> {name}")
        # structural look
        i = 0
        recs = []
        while i + 5 <= len(buf):
            ctype = buf[i]
            ver = struct.unpack_from(">H", buf, i + 1)[0]
            ln = struct.unpack_from(">H", buf, i + 3)[0]
            if ctype in (20, 21, 22, 23) and 0x0300 <= ver <= 0x0304 and ln <= 18000:
                recs.append((i, ctype, ver, ln))
                i += 5 + ln
            else:
                i += 1
        print(f"     TLS records found: {len(recs)}, first 8: {recs[:8]}")
        if recs:
            for r in recs[:5]:
                print(f"       @{r[0]} type={r[1]} ver={r[2]:#06x} len={r[3]}")
        # entropy
        import numpy as np
        a = np.frombuffer(buf, dtype=np.uint8)
        c = np.bincount(a, minlength=256)
        pp = c[c > 0] / len(a)
        print(f"     entropy {-(pp*np.log2(pp)).sum():.3f}")


if __name__ == "__main__":
    main()
