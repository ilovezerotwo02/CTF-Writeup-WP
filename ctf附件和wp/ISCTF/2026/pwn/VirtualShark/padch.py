#!/usr/bin/env python3
"""padch.py -- two channels every earlier pass called "normal padding" and
never examined byte by byte.

CHANNEL A: Ethernet frame padding.  Bytes between end-of-IPv4-packet and the
           captured frame length are normally ZERO.  ~8448 such bytes exist.
           If the sender filled them with anything else, that is data.

CHANNEL B: TCP option PADDING CHOICE.  RFC 793 pads the option field to a
           4-byte boundary.  The pad used is EOL(0x00) or NOP(0x01) and either
           is legal.  Which one a sender picks, per packet, is a free bit that
           no TCP stack validates and no parser reports.  37666 packets
           -> ~4700 bytes.  This channel is NOT in lead's tested field list
           (that list had ttl/tos/ipid/win/urp/doff/tsval/tsecr/seq/ack).

CHANNEL C: IPv4 header padding (ihl>5 filler), and the reserved flag bit.
"""
import struct, sys
from collections import Counter

CAP = "chal.pcapng"

data = open(CAP, "rb").read()
print("file %d bytes" % len(data))

off = 0
npkt = 0
pad_bytes = []          # channel A: bytes after ip total_length
pad_by_pkt = []         # per-packet list of pad bytes (for run analysis)
optpad_bits = []        # channel B: list of (padbyte, padlen, direction)
ip_hdr_leftover = []
resv_bits = []
ttl_seq = []

BODY = {6: 20}


def parse_options(buf, n):
    """return (list of (kind,len,data), total consumed, padding bytes)"""
    i = 0
    opts = []
    while i < n:
        k = buf[i]
        if k == 0:  # EOL
            opts.append((0, 1, b""))
            i += 1
            return opts, i, buf[i:n]
        if k == 1:  # NOP
            opts.append((1, 1, b""))
            i += 1
            continue
        if i + 1 >= n:
            return opts, i, buf[i:n]
        ln = buf[i + 1]
        if ln < 2 or i + ln > n:
            return opts, i, buf[i:n]
        opts.append((k, ln, buf[i + 2:i + ln]))
        i += ln
    return opts, i, b""


while off + 12 <= len(data):
    bt = struct.unpack_from("<I", data, off)[0]
    bl = struct.unpack_from("<I", data, off + 4)[0]
    if bl < 12 or off + bl > len(data):
        print("bad block at %d type=%d len=%d" % (off, bt, bl))
        break
    if bt == 6:
        cap = struct.unpack_from("<I", data, off + 20)[0]
        p = off + 28
        if p + 14 <= off + bl and cap >= 14:
            eth = data[p:p + cap]
            et = struct.unpack_from(">H", eth, 12)[0]
            if et == 0x0800 and len(eth) >= 34:
                npkt += 1
                ip = eth[14:]
                ihl = (ip[0] & 0x0F) * 4
                tot = struct.unpack_from(">H", ip, 2)[0]
                ttl = ip[8]
                ttl_seq.append(ttl)
                resv_bits.append((ip[6] >> 5) & 7)
                # ---- channel A ----
                if 14 + tot < len(eth):
                    pb = ip[tot:]
                    pad_bytes.extend(pb)
                    pad_by_pkt.append(pb)
                # ---- channel C: ip options area ----
                if ihl > 20 and ihl <= tot:
                    ip_hdr_leftover.append(bytes(ip[20:ihl]))
                # ---- channel B ----
                if ip[9] == 6 and tot >= ihl + 20:
                    tcp = ip[ihl:]
                    thl = ((tcp[12] >> 4) & 0x0F) * 4
                    olen = thl - 20
                    if 0 < olen <= 40 and ihl + thl <= tot:
                        ob = tcp[20:thl]
                        opts, consumed, padding = parse_options(ob, olen)
                        d = 0 if struct.unpack_from(">H", tcp, 2)[0] == 8000 else 1
                        optpad_bits.append((bytes(padding), len(padding), d, bytes(ob)))
    off += (bl + 3) & ~3

print("\npackets=%d  ethernet-padded packets=%d  total pad bytes=%d" %
      (npkt, len(pad_by_pkt), len(pad_bytes)))

print("\n" + "=" * 78)
print("CHANNEL A : Ethernet padding content")
print("=" * 78)
c = Counter(pad_bytes)
print("distinct pad byte values: %d" % len(c))
print("histogram:", dict(sorted(c.items())))
nz = [b for b in pad_bytes if b]
print("nonzero pad bytes: %d / %d" % (len(nz), len(pad_bytes)))
if nz:
    print("first nonzero:", nz[:32])
print("concatenated pad stream first 64:", bytes(pad_bytes[:64]).hex())

print("\n" + "=" * 78)
print("CHANNEL B : TCP option padding (EOL vs NOP)")
print("=" * 78)
pc = Counter((pp, n, d) for pp, n, d, _ in optpad_bits)
for k, v in sorted(pc.items(), key=lambda x: -x[1]):
    print("  pad=%r len=%d dir=%d : %d" % (k[0], k[1], k[2], v))

# per-packet pad descriptor in capture order -> bit stream
print("\nper-packet padding descriptor count = %d" % len(optpad_bits))
desc = Counter((len(p), (p[0] if p else -1)) for p, _, _, _ in optpad_bits)
print("descriptor histogram (padlen, firstpadbyte):")
for k, v in sorted(desc.items(), key=lambda x: -x[1]):
    print("   %r : %d" % (k, v))

# Build candidate bit streams.
# candidate 1: one bit per packet = (padding[0] == 0x01) when padding exists
b1 = bytearray()
for p, _, _, _ in optpad_bits:
    b1.append(1 if (len(p) > 0 and p[0] == 0x01) else 0)
# candidate 2: only packets that HAVE padding
b2 = bytearray()
for p, _, _, _ in optpad_bits:
    if len(p) == 1:
        b2.append(1 if p[0] == 0x01 else 0)
# candidate 3: ALL padding bytes verbatim (only 0x00/0x01 expected)
b3 = bytearray()
for p, _, _, _ in optpad_bits:
    b3.extend(p)


def packbits(bits, msb=True, inv=False):
    out = bytearray()
    for i in range(0, len(bits) - 7, 8):
        v = 0
        for j in range(8):
            bit = bits[i + j]
            if inv:
                bit ^= 1
            if msb:
                v = (v << 1) | bit
            else:
                v |= bit << j
        out.append(v)
    return bytes(out)


MAGICS = [b"ISCTF", b"ISCTF{", b"flag{", b"CTF{", b"PK\x03\x04", b"\x89PNG",
          b"GIF89a", b"%PDF", b"\x1f\x8b\x08", b"7z\xbc\xaf", b"Rar!", b"\x7fELF",
          b"BZh9", b"UklGR", b"{\"", b"http"]


def scan(name, raw):
    best = 0.0
    hits = []
    for m in MAGICS:
        i = raw.find(m)
        if i >= 0:
            hits.append((m, i))
    pr = sum(1 for ch in raw if 32 <= ch < 127) / max(len(raw), 1)
    if hits or pr > 0.70:
        print("  %-28s len=%-6d printable=%.3f hits=%s" %
              (name, len(raw), pr, hits))
    return pr


print("\n" + "=" * 78)
print("decoding channel B bit streams")
print("=" * 78)
for nm, bits in (("all_pkts(pad==NOP)", b1), ("only_1byte_pad", b2)):
    print(" %s: bits=%d" % (nm, len(bits)))
    for msb in (True, False):
        for inv in (False, True):
            raw = packbits(bits, msb, inv)
            scan("%s msb=%s inv=%s" % (nm, msb, inv), raw)
            print("    msb=%s inv=%s len=%d first16=%s" %
                  (msb, inv, len(raw), raw[:16].hex()))

print("\nchannel B verbatim pad bytes: len=%d values=%s" %
      (len(b3), dict(Counter(b3))))
raw3 = bytes(b3)
print("  raw first 64: %s" % raw3[:64].hex())
for m in MAGICS:
    i = raw3.find(m)
    if i >= 0:
        print("  HIT %r at %d" % (m, i))

print("\n" + "=" * 78)
print("CHANNEL C : IPv4 options area + reserved flag bits")
print("=" * 78)
print("ipv4 packets with ihl>20: %d" % len(ip_hdr_leftover))
if ip_hdr_leftover:
    allip = b"".join(ip_hdr_leftover)
    print("  total ip-option bytes=%d distinct blobs=%d" %
          (len(allip), len(set(ip_hdr_leftover))))
    print("  histogram:", dict(Counter(allip)))
print("reserved/df/mf flag nibble hist:", dict(Counter(resv_bits)))

print("\n" + "=" * 78)
print("TTL stream (for completeness, lead covered this)")
print("=" * 78)
print("ttl hist:", dict(Counter(ttl_seq)))
