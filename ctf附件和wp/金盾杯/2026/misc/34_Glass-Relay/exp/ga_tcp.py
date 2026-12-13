#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Parse the whole pcapng into per-TCP-stream byte blobs so we can look at the
main TLS conversation directly (no tshark needed)."""
import json, struct
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).parent
PCAP = Path(r"D:\桌��\jdxab\misc\103_Glass-Relay\work\incident.pcapng")
if not PCAP.exists():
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


def radiotap_strip(pkt):
    _v, _p, rlen = struct.unpack_from("<BBH", pkt, 0)
    return pkt[rlen:]


def main():
    ifaces, pkts = parse_pcapng(PCAP)
    streams = defaultdict(list)
    for ifid, ts, pkt in pkts:
        if ifid >= len(ifaces) or ifaces[ifid] != 127:
            continue
        p = radiotap_strip(pkt)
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
        sport, dport, seq, ack = struct.unpack_from(">HHII", ip, ihl)
        doff = (ip[ihl + 12] >> 4) * 4
        flags = ip[ihl + 13]
        payload = ip[ihl + doff:ihl + struct.unpack_from(">H", ip, ihl + 2)[0]]
        key = tuple(sorted([(src, sport), (dst, dport)]))
        streams[key].append((ts, seq, src, sport, dst, dport, flags, payload))

    print(f"[*] {len(streams)} TCP streams")
    ranked = sorted(streams.items(), key=lambda kv: -sum(len(x[7]) for x in kv[1]))
    for key, pkts_ in ranked[:5]:
        nbytes = sum(len(x[7]) for x in pkts_)
        print(f"   {key}: {len(pkts_)} segs, {nbytes} payload bytes")

    key, pkts_ = ranked[0]
    # reassemble by direction
    out = {}
    for direction in sorted(set((x[2], x[3]) for x in pkts_)):
        segs = [x for x in pkts_ if (x[2], x[3]) == direction]
        segs.sort(key=lambda x: x[1])
        buf = bytearray()
        base = segs[0][1]
        for _ts, seq, *_r in segs:
            off = seq - base
            if off < 0:
                continue
            if off > len(buf):
                buf += b"\0" * (off - len(buf))
            buf[off:off + len(_r[-1])] = _r[-1]
        out[direction] = bytes(buf)
        print(f"   dir {direction}: {len(buf)} bytes")

    for direction, blob in out.items():
        name = f"tcp_{direction[0].replace('.','_')}_{direction[1]}.bin"
        (HERE / name).write_bytes(blob)
        print(f"[*] saved {name} ({len(blob)} bytes)")
        # TLS record walk
        i = 0
        recs = []
        while i + 5 <= len(blob):
            ctype = blob[i]
            ver = struct.unpack_from(">H", blob, i + 1)[0]
            ln = struct.unpack_from(">H", blob, i + 3)[0]
            if ctype not in (20, 21, 22, 23) or not (0x0300 <= ver <= 0x0304) or ln > 20000:
                i += 1
                continue
            recs.append((ctype, ver, ln))
            i += 5 + ln
        print(f"     TLS records: {len(recs)}; first: {recs[:6]}")


if __name__ == "__main__":
    main()
