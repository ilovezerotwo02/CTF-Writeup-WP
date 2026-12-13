#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Careful per-packet reassembly of the two suspect connections (chunk 548, 589).
# Uses raw pcapng EPBs, seq-based placement, and reports overlaps/gaps.
import struct, sys, binascii

PCAP = "/home/zerotwo/isctf4/vs/chal.pcapng"
VS = "/home/zerotwo/isctf4/vs"
out = []
def P(*a):
    s = " ".join(str(x) for x in a); out.append(s); print(s)

def parse_pcapng(path):
    d = open(path, "rb").read()
    off = 0
    n = len(d)
    idb = {}
    pkts = []
    while off + 12 <= n:
        btype = struct.unpack("<I", d[off:off+4])[0]
        blen = struct.unpack("<I", d[off+4:off+8])[0]
        if blen < 12 or off + blen > n:
            break
        body = d[off+8:off+blen-4]
        if btype == 1:  # IDB
            linktype = struct.unpack("<H", body[0:2])[0]
            idb[0] = linktype
        elif btype == 6:  # EPB
            iface, tsh, tsl, caplen, origlen = struct.unpack("<IIIII", body[0:20])
            pkts.append(body[20:20+caplen])
        off += blen
    return pkts

def eth_ip_tcp(fr):
    if len(fr) < 14: return None
    eth = fr[:14]
    etype = struct.unpack(">H", eth[12:14])[0]
    if etype != 0x0800: return None
    ip = fr[14:]
    if len(ip) < 20: return None
    ihl = (ip[0] & 0xF) * 4
    tot = struct.unpack(">H", ip[2:4])[0]
    proto = ip[9]
    if proto != 6: return None
    src = ip[12:16]; dst = ip[16:20]
    tcp = ip[ihl:tot]
    if len(tcp) < 20: return None
    sp, dp = struct.unpack(">HH", tcp[0:4])
    seq = struct.unpack(">I", tcp[4:8])[0]
    doff = ((tcp[12] >> 4) & 0xF) * 4
    flags = tcp[13]
    payload = tcp[doff:]
    return dict(src=src, dst=dst, sp=sp, dp=dp, seq=seq, flags=flags, pl=payload)

def main():
    pkts = parse_pcapng(PCAP)
    P("packets", len(pkts))
    # select connections by server port 8000 and client port in {60843, 55137}
    want = {60843, 55137}
    sel = []
    for i, fr in enumerate(pkts):
        r = eth_ip_tcp(fr)
        if not r: continue
        if r["sp"] == 8000 or r["dp"] == 8000:
            cp = r["sp"] if r["dp"] == 8000 else r["dp"]
            if cp in want:
                sel.append((i, r))
    P("selected packets", len(sel))

    # group by client port
    byc = {}
    for i, r in sel:
        cp = r["sp"] if r["dp"] == 8000 else r["dp"]
        byc.setdefault(cp, []).append((i, r))

    for cp in sorted(byc):
        P("=" * 70)
        P("client port", cp, "packets", len(byc[cp]))
        # server->client stream
        s2c = [(i, r) for i, r in byc[cp] if r["sp"] == 8000]
        c2s = [(i, r) for i, r in byc[cp] if r["dp"] == 8000]
        P("  s2c pkts", len(s2c), " c2s pkts", len(c2s))
        for lbl, lst in (("s2c", s2c), ("c2s", c2s)):
            P("  --- %s ---" % lbl)
            for i, r in lst:
                P("    pkt#%5d seq=%08x flags=%02x len=%5d  %s" %
                  (i, r["seq"], r["flags"], len(r["pl"]),
                   repr(r["pl"][:40])))
        # rebuild s2c
        if s2c:
            isn = s2c[0][1]["seq"]
            P("  s2c ISN=%08x" % isn)
            # absolute offsets
            segs = []
            for i, r in s2c:
                d = ((r["seq"] - isn + 0x80000000) & 0xFFFFFFFF) - 0x80000000
                if len(r["pl"]) == 0: continue
                segs.append((d, r["pl"], i))
            segs.sort()
            end = 0
            buf = bytearray()
            for d, pl, i in segs:
                if d > len(buf):
                    P("    GAP at %d (pkt#%d d=%d) filling zeros" % (len(buf), i, d))
                    buf.extend(b"\x00" * (d - len(buf)))
                if d < len(buf):
                    # overlap: check consistency
                    ov = min(len(buf) - d, len(pl))
                    same = buf[d:d+ov] == pl[:ov]
                    P("    OVERLAP pkt#%d d=%d ov=%d consistent=%s" % (i, d, ov, same))
                    if same:
                        buf.extend(pl[ov:])
                    else:
                        buf[d:] = pl[:len(buf)-d] if len(pl) >= len(buf)-d else pl
                        if len(pl) > len(buf)-d:
                            buf.extend(pl[len(buf)-d:])
                else:
                    buf.extend(pl)
            P("  rebuilt s2c len", len(buf))
            p = buf.find(b"RWV1")
            P("  RWV1 at", p)
            if p >= 0:
                hdr = bytes(buf[p:p+28])
                idx = struct.unpack(">I", hdr[14:18])[0]
                declen = struct.unpack(">H", hdr[22:24])[0]
                crc = struct.unpack(">I", hdr[24:28])[0]
                body = bytes(buf[p+28:p+28+declen])
                real = binascii.crc32(body) & 0xFFFFFFFF
                P("  idx=%d declen=%d bodylen=%d crc_hdr=%08x crc_real=%08x MATCH=%s" %
                  (idx, declen, len(body), crc, real, crc == real))
                open(VS + "/fix_%d.bin" % idx, "wb").write(body)
                P("  dumped fix_%d.bin" % idx)

main()
open(VS + "/_fix.txt", "w").write("\n".join(out))
