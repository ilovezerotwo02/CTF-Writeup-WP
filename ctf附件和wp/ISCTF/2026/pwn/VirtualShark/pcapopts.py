#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# pcapopts.py -- exhaustive pcapng block/option dump + timestamp covert-channel scan
import struct, sys, collections
VS = "/home/zerotwo/isctf4/vs"
out = []
def P(*a):
    s = " ".join(str(x) for x in a); out.append(s); print(s, flush=True)

data = open(VS + "/chal.pcapng", "rb").read()
P("file size", len(data))

OPT_NAMES = {1:"opt_comment",2:"if_name",3:"if_description",4:"if_IPv4addr",5:"if_IPv6addr",
             6:"if_MACaddr",7:"if_EUIaddr",8:"if_speed",9:"if_tsresol",10:"if_tzone",
             11:"if_filter",12:"if_os",13:"if_fcslen",14:"if_tsoffset",
             193:"custom_193",2988:"custom_2988",2989:"custom_2989",19372:"custom_19372",
             0xC0DE:"custom_C0DE",0x0BAD:"custom_0BAD"}

def parse_opts(buf, endian):
    """returns list of (code, name, value_bytes), and bytes consumed (>=0) or -1 if malformed"""
    res = []
    i = 0
    while i + 4 <= len(buf):
        code, ln = struct.unpack(endian + "HH", buf[i:i+4])
        if code == 0:
            return res, i + 4
        pad = (4 - (ln % 4)) % 4
        if i + 4 + ln + pad > len(buf):
            return res, -1
        res.append((code, OPT_NAMES.get(code, "opt_%d" % code), buf[i+4:i+4+ln]))
        i += 4 + ln + pad
    return res, -1

off = 0
epbs = []          # (ts_high, ts_low, caplen, origlen, nopts)
all_opt_hits = collections.Counter()
opt_values = collections.defaultdict(list)
first_ts = None
ifaces = []
pkt_ts = []
nblocks = collections.Counter()
nb = 0
while off + 12 <= len(data):
    btype = struct.unpack_from("<I", data, off)[0]
    if btype == 0x0A0D0D0A:
        bom = data[off+8:off+12]
        endian = "<" if bom == b"\x4d\x3c\x2b\x1a" else ">"
        blen = struct.unpack_from(endian + "I", data, off+4)[0]
        nblocks["SHB"] += 1; nb += 1
        body = data[off+12:off+blen-4]
        # skip major/minor + section length (2+2+8)
        opts, used = parse_opts(body[12:], endian)
        P("SHB @%d len=%d endian=%s version=%s seclen=%d" % (off, blen, endian,
          struct.unpack_from(endian+"HH", data, off+12), struct.unpack_from(endian+"q", data, off+16)[0]))
        for c, n, v in opts:
            P("   SHB opt %-20s = %r" % (n, v))
            if c == 1: opt_values["SHB_comment"].append(v)
        off += blen; continue
    endian = "<" if data[-4:] == b"\x00\x00\x00\x00" or True else "<"
    blen = struct.unpack_from("<I", data, off+4)[0]
    if blen < 12 or off + blen > len(data):
        P("!! bad block length %d at %d type=0x%08x" % (blen, off, btype)); break
    if btype == 0x00000001:   # IDB
        nblocks["IDB"] += 1; nb += 1
        linktype, rsv, snap = struct.unpack_from("<HHI", data, off+8)
        ifaces.append(dict(linktype=linktype, snap=snap))
        P("IDB @%d len=%d linktype=%d snaplen=%d" % (off, blen, linktype, snap))
        opts, used = parse_opts(data[off+16:off+blen-4], "<")
        for c, n, v in opts:
            P("   IDB opt %-20s = %r" % (n, v))
            if c == 1: opt_values["IDB_comment"].append(v)
        off += blen; continue
    if btype == 0x00000006:   # EPB
        nblocks["EPB"] += 1; nb += 1
        iface, tsh, tsl, caplen, origlen = struct.unpack_from("<IIIII", data, off+8)
        pstart = off + 28
        payload = data[pstart:pstart+caplen]
        optstart = pstart + caplen + ((4 - (caplen % 4)) % 4)
        opts, used = parse_opts(data[optstart:off+blen-4], "<")
        if opts:
            for c, n, v in opts:
                all_opt_hits[n] += 1
                if len(opt_values[n]) < 20: opt_values[n].append(v)
        ts = (tsh << 32) | tsl
        pkt_ts.append(ts)
        if first_ts is None: first_ts = ts
        off += blen; continue
    if btype == 0x00000003:   # SPB
        nblocks["SPB"] += 1; nb += 1
        origlen = struct.unpack_from("<I", data, off+8)[0]
        off += 16 + ((origlen+3)//4*4); continue
    if btype == 0x00000002:   # PB
        nblocks["PB"] += 1; nb += 1
        off += blen; continue
    P("!! unknown block type 0x%08x at %d len=%d" % (btype, off, blen))
    nblocks["UNK"] += 1
    off += blen

P("blocks:", dict(nblocks), "total", nb)
P("consumed", off, "of", len(data), "trailing bytes", len(data) - off)
if len(data) - off > 0:
    P("TRAILING RAW:", data[off:off+200])
P("EPBs", len(pkt_ts))
P("option usage:", dict(all_opt_hits))
for k, v in opt_values.items():
    P("--- %s (%d shown) ---" % (k, len(v)))
    for x in v[:20]:
        P("   ", x[:160])

# ---- timestamp covert channel ----
P("\n=== timestamp analysis ===")
P("first", pkt_ts[0], "last", pkt_ts[-1], "span_us", pkt_ts[-1]-pkt_ts[0])
d = [pkt_ts[i+1]-pkt_ts[i] for i in range(len(pkt_ts)-1)]
neg = sum(1 for x in d if x < 0)
zero = sum(1 for x in d if x == 0)
P("deltas: negative %d zero %d  min %d max %d" % (neg, zero, min(d), max(d)))
c = collections.Counter(d)
P("top15 deltas:", c.most_common(15))
lsb = [x & 1 for x in pkt_ts]
P("ts LSB ones %.4f" % (sum(lsb)/len(lsb)))
for k in (2,4,8,16,1000):
    bits = [(x & (k-1)) for x in pkt_ts]
    cc = collections.Counter(bits)
    P("ts & %d : %d distinct, top5 %s" % (k-1, len(cc), cc.most_common(5)))
# pack ts low bits into bytes and look for ascii
for nm, bits in (("lsb1", [(x>>0)&1 for x in pkt_ts]),
                 ("lsb2", [(x>>1)&1 for x in pkt_ts]),
                 ("lsb3", [(x>>2)&1 for x in pkt_ts]),
                 ("d1", [abs(x)&1 for x in d])):
    bb = bytearray()
    for i in range(0, len(bits)-7, 8):
        v = 0
        for j in range(8): v = (v<<1) | bits[i+j]
        bb.append(v)
    s = bytes(bb)
    hits = [m for m in (b"ISCTF", b"flag{", b"CTF{", b"PK\x03\x04", b"\x89PNG") if m in s]
    pr = sum(1 for ch in s if 32 <= ch < 127)/max(len(s),1)
    P("%s -> %d bytes, printable %.3f, magic %s" % (nm, len(s), pr, hits))

open(VS + "/_pcapopts.txt", "w").write("\n".join(out))
print("done")
