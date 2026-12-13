#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract the custom UDP protocol from incident.pcapng (no tshark on Windows)."""
import struct
import sys
from pathlib import Path

PCAP = Path(r"D:\桌面\jdxab\misc\103_Glass-Relay\work\incident.pcapng")


def blocks(data):
    """Yield (type, body) for each pcapng block."""
    off = 0
    n = len(data)
    while off + 8 <= n:
        btype, blen = struct.unpack_from("<II", data, off)
        if blen < 12 or off + blen > n:
            break
        yield btype, data[off + 8:off + blen - 4]
        off += blen


def parse():
    data = PCAP.read_bytes()
    off = 0
    pkts = []          # (ts_us, linktype, raw)
    ifaces = []
    n = len(data)
    while off + 8 <= n:
        btype, blen = struct.unpack_from("<II", data, off)
        if blen < 12 or off + blen > n:
            break
        body = data[off + 8:off + blen - 4]
        if btype == 1:                      # IDB
            lt = struct.unpack_from("<H", body, 0)[0]
            ifaces.append(lt)
        elif btype == 6:                    # EPB
            ifid, tsh, tsl, caplen, _orig = struct.unpack_from("<IIIII", body, 0)
            pkt = body[20:20 + caplen]
            pkts.append((ifid, (tsh << 32) | tsl, pkt))
        elif btype == 3:                    # SPB
            pkts.append((0, 0, body[4:]))
        off += blen
    print(f"[*] interfaces: {ifaces}")
    print(f"[*] packets: {len(pkts)}")
    return ifaces, pkts


def radiotap_strip(pkt):
    ver, pad, rlen = struct.unpack_from("<BBH", pkt, 0)
    return pkt[rlen:]


def main():
    ifaces, pkts = parse()
    out = []
    for ifid, ts, pkt in pkts:
        lt = ifaces[ifid] if ifid < len(ifaces) else None
        if lt == 127:                       # radiotap
            pkt = radiotap_strip(pkt)
            if len(pkt) < 24:
                continue
            fc = struct.unpack_from("<H", pkt, 0)[0]
            ftype = (fc >> 2) & 0x3
            subtype = (fc >> 4) & 0xF
            to_ds = (fc >> 8) & 1
            from_ds = (fc >> 9) & 1
            # 802.11 header length
            hlen = 24
            if (ftype, subtype) in ((2, 4),) or ((fc >> 8) & 0x3):
                pass
            if ftype != 2:
                continue                    # data frames only
            qos = subtype & 0x8
            if qos:
                hlen += 2
            if to_ds and from_ds:
                hlen += 6
            payload = pkt[hlen:]
            if len(payload) < 8:
                continue
            # LLC/SNAP
            if payload[:3] == b"\xaa\xaa\x03":
                ethertype = struct.unpack_from(">H", payload, 6)[0]
                if ethertype != 0x0800:
                    continue
                ip = payload[8:]
            else:
                continue
            out.append((ts, ip))
    print(f"[*] IPv4 payloads from 802.11: {len(out)}")

    udp = []
    for ts, ip in out:
        if len(ip) < 20:
            continue
        ihl = (ip[0] & 0xF) * 4
        if (ip[9] != 17):
            continue
        sp, dp, ulen, csum = struct.unpack_from(">HHHH", ip, ihl)
        payload = ip[ihl + 8:ihl + ulen]
        src = ".".join(str(b) for b in ip[12:16])
        dst = ".".join(str(b) for b in ip[16:20])
        udp.append((ts, src, sp, dst, dp, payload))

    print(f"[*] UDP datagrams: {len(udp)}")
    from collections import Counter
    c = Counter((u[1], u[2], u[3], u[4]) for u in udp)
    for k, v in c.most_common(10):
        print(f"    {k[0]}:{k[1]} -> {k[2]}:{k[3]}  x{v}")

    # dump all payloads for the main flows
    import json
    ser = [{"ts": t, "src": s, "sp": sp, "dst": d, "dp": dp, "hex": p.hex()}
           for t, s, sp, d, dp, p in udp]
    p = Path(__file__).parent / "udp.json"
    p.write_text(json.dumps(ser), encoding="utf-8")
    print(f"\n[*] saved {p}")


if __name__ == "__main__":
    main()
