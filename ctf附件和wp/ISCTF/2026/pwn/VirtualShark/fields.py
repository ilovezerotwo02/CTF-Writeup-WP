#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# fields.py -- extract EVERY per-packet scalar field and hunt for a PRNG(seed) relation
#             esp. TCP ISN (32-bit) and client ephemeral ports (16-bit)
import struct, collections, itertools, sys, json
VS = "/home/zerotwo/isctf4/vs"
out = []
def P(*a):
    s = " ".join(str(x) for x in a); out.append(s); print(s, flush=True)

SEED = 0x51A7C3D1
data = open(VS + "/chal.pcapng", "rb").read()

# ---------- pcapng walk ----------
recs = []
off = 0
while off + 12 <= len(data):
    bt = struct.unpack_from("<I", data, off)[0]
    blen = struct.unpack_from("<I", data, off+4)[0]
    if blen < 12: break
    if bt == 6:
        iface, tsh, tsl, caplen, origlen = struct.unpack_from("<IIIII", data, off+8)
        payload = data[off+28:off+28+caplen]
        recs.append(((tsh << 32) | tsl, payload))
    off += blen
P("EPBs", len(recs))

# ---------- packet parse ----------
pk = []
for ts, b in recs:
    if len(b) < 34: continue
    eth_type = struct.unpack_from(">H", b, 12)[0]
    p = 14
    while eth_type in (0x8100, 0x88a8):
        eth_type = struct.unpack_from(">H", b, p+2)[0]; p += 4
    if eth_type != 0x0800: continue
    ip = b[p:]
    ihl = (ip[0] & 0xF) * 4
    tot = struct.unpack_from(">H", ip, 2)[0]
    ipid = struct.unpack_from(">H", ip, 4)[0]
    fragoff = struct.unpack_from(">H", ip, 6)[0]
    ttl = ip[8]; proto = ip[9]
    src = ip[12:16]; dst = ip[16:20]
    if proto != 6: continue
    tcp = ip[ihl:tot]
    if len(tcp) < 20: continue
    sport, dport, seq, ack = struct.unpack_from(">HHII", tcp, 0)
    off_flags = struct.unpack_from(">H", tcp, 12)[0]
    doff = (off_flags >> 12) * 4
    flags = off_flags & 0x1FF
    win = struct.unpack_from(">H", tcp, 14)[0]
    csum = struct.unpack_from(">H", tcp, 16)[0]
    urg = struct.unpack_from(">H", tcp, 18)[0]
    opts = tcp[20:doff]
    pk.append(dict(ts=ts, ipid=ipid, ttl=ttl, sport=sport, dport=dport,
                   seq=seq, ack=ack, flags=flags, win=win, csum=csum, urg=urg,
                   opts=opts, src=src, dst=dst, plen=len(tcp)-doff))
P("TCP packets", len(pk))

SRV = bytes([124, 220, 156, 143])
syn = [r for r in pk if r["flags"] == 0x02]
synack = [r for r in pk if r["flags"] == 0x12]
P("SYN", len(syn), "SYNACK", len(synack))

# identify direction: SYN src = client
isn_c = [r["seq"] for r in syn]                  # client ISN
isn_s = [r["seq"] for r in synack]               # server ISN
cport = [r["sport"] for r in syn]                # client ephemeral port
sport_srv = [r["dport"] for r in syn]
P("client ISN sample:", [hex(x) for x in isn_c[:8]])
P("server ISN sample:", [hex(x) for x in isn_s[:8]])
P("client ports sample:", cport[:16])
P("client ISN distinct", len(set(isn_c)), "server ISN distinct", len(set(isn_s)))

def unpack_list(name, vals, fmt):
    b = b"".join(struct.pack(fmt, v & ((1 << (8*struct.calcsize(fmt))) - 1)) for v in vals)
    P("  %-22s n=%4d  bytes=%5d  printable=%.3f  magic=%s" % (
        name, len(vals), len(b),
        sum(1 for x in b if 32 <= x < 127)/max(len(b),1),
        [m for m in (b"ISCTF", b"flag{", b"CTF{", b"PK\x03\x04", b"\x89PNG") if m in b]))
    return b

P("\n=== candidate payload byte-streams ===")
streams = {}
streams["isn_c_le"] = unpack_list("isn_c le", isn_c, "<I")
streams["isn_c_be"] = unpack_list("isn_c be", isn_c, ">I")
streams["isn_s_le"] = unpack_list("isn_s le", isn_s, "<I")
streams["isn_s_be"] = unpack_list("isn_s be", isn_s, ">I")
streams["isn_c_lo8"] = unpack_list("isn_c low8", [x & 0xFF for x in isn_c], "B")
streams["isn_c_hi8"] = unpack_list("isn_c high8", [(x >> 24) & 0xFF for x in isn_c], "B")
streams["isn_s_lo8"] = unpack_list("isn_s low8", [x & 0xFF for x in isn_s], "B")
streams["isn_s_hi8"] = unpack_list("isn_s high8", [(x >> 24) & 0xFF for x in isn_s], "B")
streams["port_le"] = unpack_list("client port le", cport, "<H")
streams["port_be"] = unpack_list("client port be", cport, ">H")
streams["port_lo"] = unpack_list("client port low", [x & 0xFF for x in cport], "B")
streams["port_hi"] = unpack_list("client port high", [x >> 8 for x in cport], "B")
streams["isn_c_xor_s"] = unpack_list("isn_c^isn_s le", [a ^ b for a, b in zip(isn_c, isn_s)], "<I")
streams["isn_c_sub_s"] = unpack_list("isn_c-isn_s le", [(a - b) & 0xFFFFFFFF for a, b in zip(isn_c, isn_s)], "<I")
streams["ipid_syn_le"] = unpack_list("ipid(syn) le", [r["ipid"] for r in syn], "<H")

# ---------- PRNG sequences ----------
def seq_glibc(n, seed):
    # glibc rand() = random(); TYPE_3
    r = [0]*(344)
    r[0] = seed
    for i in range(1, 31):
        r[i] = (16807 * r[i-1]) % 2147483647
        if r[i] < 0: r[i] += 2147483647
    for i in range(31, 34):
        r[i] = r[i-31]
    for i in range(34, 344):
        r[i] = (r[i-31] + r[i-3]) & 0xFFFFFFFF
    res = []
    for i in range(344, 344+n):
        v = (r[i-31] + r[i-3]) & 0xFFFFFFFF
        r.append(v)
        res.append(v >> 1)
    return res

def seq_mt(n, seed):
    N, M = 624, 397
    mt = [0]*N
    mt[0] = seed & 0xFFFFFFFF
    for i in range(1, N):
        mt[i] = (1812433253 * (mt[i-1] ^ (mt[i-1] >> 30)) + i) & 0xFFFFFFFF
    idx = [N]
    def gen():
        if idx[0] >= N:
            for i in range(N):
                y = (mt[i] & 0x80000000) + (mt[(i+1) % N] & 0x7fffffff)
                mt[i] = mt[(i+M) % N] ^ (y >> 1) ^ (0x9908B0DF if y & 1 else 0)
            idx[0] = 0
        y = mt[idx[0]]; idx[0] += 1
        y ^= y >> 11
        y ^= (y << 7) & 0x9D2C5680
        y ^= (y << 15) & 0xEFC60000
        y ^= y >> 18
        return y & 0xFFFFFFFF
    return [gen() for _ in range(n)]

def seq_xorshift(n, seed):
    x = seed & 0xFFFFFFFF or 1
    r = []
    for _ in range(n):
        x ^= (x << 13) & 0xFFFFFFFF
        x ^= x >> 17
        x ^= (x << 5) & 0xFFFFFFFF
        x &= 0xFFFFFFFF
        r.append(x)
    return r

def seq_lcg(n, seed, a=1103515245, c=12345, m=1 << 32):
    x = seed
    r = []
    for _ in range(n):
        x = (a*x + c) % m
        r.append(x)
    return r

GENS = {
 "glibc_rand": lambda n: seq_glibc(n, SEED),
 "mt19937": seq_mt,
 "xorshift32": seq_xorshift,
 "lcg_nr": lambda n: seq_lcg(n, SEED),
 "lcg_ansi": lambda n: seq_lcg(n, SEED, 1103515245, 12345, 1 << 31),
 "lcg_msvc": lambda n: seq_lcg(n, SEED, 214013, 2531011, 1 << 32),
 "seed_only": lambda n: [SEED]*n,
}

P("\n=== PRNG(seed) vs stream-prefix relation ===")
NUM = 800
computed = {}
for gname, g in GENS.items():
    try:
        computed[gname] = g(NUM)
    except Exception as e:
        P("gen %s FAILED %s" % (gname, e))
P("generators ready:", list(computed))

def test_against(name, vals, width, extractors):
    """for each generator/extractor, report count of positions where inserted stream equals vals"""
    best = []
    for gname, sq in computed.items():
        for ename, ef in extractors.items():
            s = [ef(v) & ((1 << width) - 1) for v in sq[:len(vals)]]
            m = sum(1 for a, b in zip(s, vals) if a == b)
            if m > 0:
                best.append((m, gname, ename))
    best.sort(reverse=True)
    P("  %-16s len=%3d best matches: %s" % (name, len(vals), best[:6] if best else "NONE"))

EX32 = {"id": lambda v: v, "lo24": lambda v: v & 0xFFFFFF,
        "hi8": lambda v: v >> 24, "lo8": lambda v: v & 0xFF,
        "hi16": lambda v: v >> 16, "lo16": lambda v: v & 0xFFFF}
EX16 = {"id": lambda v: v, "lo8": lambda v: v & 0xFF, "hi8": lambda v: v >> 8,
        "hi16": lambda v: v >> 16, "lo16": lambda v: v & 0xFFFF}

P("\n-- ISN(server) vs PRNG --");  test_against("isn_s", isn_s, 32, EX32)
P("-- ISN(client) vs PRNG --");    test_against("isn_c", isn_c, 32, EX32)
P("-- client port vs PRNG --");    test_against("cport", cport, 16, EX16)

# ---------- ports sequential? ----------
P("\n=== client port structure ===")
P("min %d max %d distinct %d" % (min(cport), max(cport), len(set(cport))))
d = [cport[i+1]-cport[i] for i in range(len(cport)-1)]
P("deltas: min %d max %d  top10 %s" % (min(d), max(d), collections.Counter(d).most_common(10)))

# ---------- window sizes / urg / reserved ----------
P("\n=== other scalars ===")
P("win distinct", len(set(r["win"] for r in pk)), "top5", collections.Counter(r["win"] for r in pk).most_common(5))
P("urg nonzero", sum(1 for r in pk if r["urg"]))
P("ack==0 count", sum(1 for r in pk if r["ack"] == 0))
# timestamps option values
tsopt = []
for r in pk:
    o = r["opts"]; i = 0
    while i + 1 < len(o):
        k = o[i]
        if k == 0: break
        if k == 1: i += 1; continue
        ln = o[i+1]
        if ln < 2: break
        if k == 8 and ln == 10:
            tsopt.append(struct.unpack_from(">II", o, i+2))
        i += ln
P("TSopt count", len(tsopt), "sample", tsopt[:5])

open(VS + "/_fields.txt", "w").write("\n".join(out))
print("done")
