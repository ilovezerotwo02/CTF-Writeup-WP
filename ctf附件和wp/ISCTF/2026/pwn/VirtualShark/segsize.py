#!/usr/bin/env python3
"""segsize.py -- untested covert channel: TCP segment payload LENGTH sequence.

Every previous TCP-field test covered ttl/tos/ipid/win/urp/doff/ts*/seq/ack.
Nobody looked at the SEQUENCE OF SEGMENT PAYLOAD SIZES, which is a classic
covert channel (a sender chooses 1424 vs 1400 vs 1380 per segment) and it is
invisible to every byte-level and header-field test.

We dump, per server->client connection:
  - the list of TCP payload lengths
  - whether the size alphabet has >1 value
and globally:
  - histogram of payload lengths
  - the binarised sequence (size != max -> 0/1), packed and scanned for magic
  - the same for "number of segments per chunk"
"""
import binascii, struct, sys
from collections import Counter, defaultdict

PCAP = "chal.pcapng"
MAGICS = [b"ISCTF", b"ISCTF{", b"flag{", b"CTF{", b"PK\x03\x04", b"\x89PNG",
          b"GIF89a", b"%PDF", b"\x1f\x8b\x08", b"7z\xbc\xaf", b"Rar!",
          b"\x7fELF", b"BZh9", b"RIFF", b'{"', b"http", b"ID3"]


def parse(path):
    data = open(path, "rb").read()
    off, out = 0, []
    while off + 12 <= len(data):
        btype, blen = struct.unpack("<II", data[off:off + 8])
        if blen < 12 or off + blen > len(data):
            break
        if btype == 0x00000006:  # EPB
            body = data[off + 8:off + blen - 4]
            iface, ts_hi, ts_lo, caplen, origlen = struct.unpack("<IIIII", body[:20])
            out.append(body[20:20 + caplen])
        off += blen
    return out


def tcp_of(pkt):
    if len(pkt) < 34:
        return None
    if pkt[12:14] != b"\x08\x00":
        return None
    ip = pkt[14:]
    if (ip[0] >> 4) != 4:
        return None
    ihl = (ip[0] & 0x0F) * 4
    tot = struct.unpack(">H", ip[2:4])[0]
    proto = ip[9]
    if proto != 6:
        return None
    src = ip[12:16]
    dst = ip[16:20]
    tcp = ip[ihl:tot]
    if len(tcp) < 20:
        return None
    sport, dport, seq = struct.unpack(">HHI", tcp[:8])
    doff = (tcp[12] >> 4) * 4
    flags = tcp[13]
    plen = tot - ihl - doff
    if plen < 0:
        plen = 0
    return (bytes(src), sport, bytes(dst), dport, seq, flags, plen, ip[8])


pkts = parse(PCAP)
print("packets parsed: %d" % len(pkts))

SRV_IP = bytes([124, 220, 156, 143])
tcp_recs = []
for p in pkts:
    r = tcp_of(p)
    if r:
        tcp_recs.append(r)
print("tcp records: %d" % len(tcp_recs))

# group by client port (each HTTP conn has a distinct client ephemeral port)
conns = defaultdict(list)
for (src, sport, dst, dport, seq, flags, plen, ttl) in tcp_recs:
    if src == SRV_IP and dport != 8000:
        conns[dport].append((seq, plen, flags, ttl))
    elif dst == SRV_IP and sport != 8000:
        conns[sport].append((seq, plen, flags, ttl))

print("connections: %d" % len(conns))

# ---- per-connection segment size tails ----
allsizes = Counter()
persz = []
multi = 0
for port, recs in conns.items():
    recs.sort()
    sizes = [r[1] for r in recs if r[1] > 0]
    if not sizes:
        continue
    allsizes.update(sizes)
    d = Counter(sizes)
    if len(d) > 2:
        multi += 1
    persz.append((port, len(sizes), tuple(sorted(d.items(), key=lambda x: -x[1])[:4])))

print("\n=== global TCP payload-size histogram (top 20) ===")
for s, c in allsizes.most_common(20):
    print("  size %6d : %6d  (%.2f%%)" % (s, c, 100.0 * c / sum(allsizes.values())))
print("distinct sizes: %d" % len(allsizes))
print("connections with >2 distinct segment sizes: %d / %d" % (multi, len(persz)))

print("\n=== sample connections (port, nsegs, top sizes) ===")
for row in persz[:12]:
    print("  ", row)

# ---- channel A: binarise the global size sequence ----
def scan(name, bits):
    if len(bits) < 64:
        return
    for order in ("msb", "lsb"):
        b = bytearray()
        for i in range(0, len(bits) - 7, 8):
            v = 0
            chunk = bits[i:i + 8]
            if order == "msb":
                for k, bit in enumerate(chunk):
                    v = (v << 1) | (bit & 1)
            else:
                for k, bit in enumerate(chunk):
                    v |= (bit & 1) << k
            b.append(v)
        for m in MAGICS:
            j = b.find(m)
            if j >= 0:
                print("  !! %s %s hit %r at %d ctx=%r" %
                      (name, order, m, j, bytes(b[max(0, j - 8):j + 32])))
        pr = sum(1 for c in b if 32 <= c < 127) / len(b)
        if pr > 0.72:
            print("  ?? %s %s printable=%.3f head=%r" % (name, order, pr, bytes(b[:48])))
    print("  %-28s bits=%d ones=%.3f" % (name, len(bits), sum(bits) / len(bits)))


print("\n=== channel A: global segment-size sequence, binarised ===")
seq_sizes = []
for (src, sport, dst, dport, seq, flags, plen, ttl) in tcp_recs:
    if plen > 0:
        seq_sizes.append(plen)
mx = allsizes.most_common(1)[0][0]
scan("size==max", [1 if s == mx else 0 for s in seq_sizes])
scan("size>1400", [1 if s > 1400 else 0 for s in seq_sizes])
med = sorted(seq_sizes)[len(seq_sizes) // 2]
scan("size>median", [1 if s > med else 0 for s in seq_sizes])

# ---- channel B: segments per chunk ----
print("\n=== channel B: segments per connection ===")
nsegs = Counter(len([r for r in recs if r[1] > 0]) for recs in conns.values())
for k in sorted(nsegs)[:20]:
    print("  nsegs %3d : %4d conns" % (k, nsegs[k]))

# ---- channel C: the exact set of distinct sizes per connection ----
print("\n=== channel C: distinct sizes per conn (how many conns share each pattern) ===")
pat = Counter()
for port, n, top in persz:
    pat[tuple(s for s, _ in top)] += 1
for p, c in pat.most_common(15):
    print("  %-40s : %d conns" % (p, c))
