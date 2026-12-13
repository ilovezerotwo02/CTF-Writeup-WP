#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Comprehensive re-audit: exact JSON, chunk sizes, CRC bitmap, flags, order predicates,
# band energies, upsampling signature.
import pickle, binascii, struct, json, sys, os
import numpy as np

VS = "/home/zerotwo/isctf4/vs"
out = []
def P(*a):
    s = " ".join(str(x) for x in a)
    out.append(s); print(s)

st, chunks = pickle.load(open(VS + "/_chunks.pkl", "rb"))
if isinstance(st, bytes):
    js = st
else:
    js = st
P("=== JSON ===")
P("json len", len(js))
P("json repr head", repr(js[:120]))
P("json repr tail", repr(js[-120:]))
try:
    j = json.loads(js)
    P("keys", list(j.keys()))
    for k, v in j.items():
        if isinstance(v, list):
            P("  ", k, "list len", len(v), "min", min(v), "max", max(v),
              "sorted==range", sorted(v) == list(range(len(v))))
        else:
            P("  ", k, "=", v)
    order = j["order"]
except Exception as e:
    P("json parse fail", e); order = None

P("=== chunk sizes ===")
ids = sorted(chunks.keys())
P("n chunks", len(ids), "min id", ids[0], "max id", ids[-1])
lens = {i: len(chunks[i]) for i in ids}
from collections import Counter
P("body len histogram", Counter(lens.values()).most_common(10))
P("total body bytes", sum(lens.values()))

P("=== per-chunk header audit ===")
bad_crc = []
flagbytes = {}
for i in ids:
    b = chunks[i]
    if b[:4] != b"RWV1":
        P("BAD MAGIC", i, b[:8]); continue
    ver = b[4]; fl = b[5]; tid = b[6:14]
    idx = struct.unpack(">I", b[14:18])[0]
    tot = struct.unpack(">I", b[18:22])[0]
    mk = b[22:24]
    crc = struct.unpack(">I", b[24:28])[0]
    body = b[28:]
    real = binascii.crc32(body) & 0xFFFFFFFF
    if real != crc:
        bad_crc.append((i, crc, real))
    flagbytes[i] = (ver, fl, tid, idx, tot, mk)
P("bad crc count", len(bad_crc), bad_crc[:20])
P("ver set", set(v[0] for v in flagbytes.values()))
P("flags set", Counter(v[1] for v in flagbytes.values()).most_common())
P("tid set", set(v[2] for v in flagbytes.values()))
P("total set", set(v[4] for v in flagbytes.values()))
P("marker set", set(v[5] for v in flagbytes.values()))
P("idx==id all", all(flagbytes[i][3] == i for i in ids))

P("=== order predicates -> bitstreams ===")
def packbits(bits, msb=True):
    n = len(bits) // 8
    b = bytearray(n)
    for k in range(n):
        v = 0
        for jb in range(8):
            bit = bits[k*8+jb]
            if msb: v = (v << 1) | bit
            else: v |= bit << jb
        b[k] = v
    return bytes(b)

def scan(name, data):
    hits = []
    for nd in [b"ISCTF", b"flag{", b"CTF{", b"PK\x03\x04", b"\x89PNG", b"%PDF", b"RIFF", b"fLaG"]:
        p = data.find(nd)
        if p >= 0: hits.append((nd, p))
    pr = sum(1 for c in data if 32 <= c < 127) / max(1, len(data))
    P("  %-34s len=%d printable=%.3f hits=%s" % (name, len(data), pr, hits))

if order is not None:
    n = len(order)
    preds = {}
    preds["gt_i"] = [1 if order[i] > i else 0 for i in range(n)]
    preds["ge_i"] = [1 if order[i] >= i else 0 for i in range(n)]
    preds["parity"] = [order[i] & 1 for i in range(n)]
    preds["up_down"] = [1 if order[i] > order[i+1] else 0 for i in range(n-1)]
    inv = [0]*n
    for i, v in enumerate(order): inv[v] = i
    preds["inv_gt_i"] = [1 if inv[i] > i else 0 for i in range(n)]
    preds["inv_parity"] = [inv[i] & 1 for i in range(n)]
    preds["idx_even_val_hi"] = [1 if (order[i] >> 1) & 1 else 0 for i in range(n)]
    # delta based
    d = [(order[i+1]-order[i]) % n for i in range(n-1)]
    preds["delta_gt_half"] = [1 if dd > n//2 else 0 for dd in d]
    preds["delta_parity"] = [dd & 1 for dd in d]
    for k, bits in preds.items():
        for msb in (True, False):
            scan(k + ("_msb" if msb else "_lsb"), packbits(bits, msb))
            scan(k + ("_msb" if msb else "_lsb") + "_inv", packbits([1-b for b in bits], msb))

P("=== band energies ===")
d = open(VS + "/out.wav", "rb").read()
i0 = 12
data = None
while i0 + 8 <= len(d):
    sz = struct.unpack("<I", d[i0+4:i0+8])[0]
    if d[i0:i0+4] == b"data":
        data = d[i0+8:i0+8+sz]; break
    i0 += 8 + sz + (sz & 1)
x = np.frombuffer(data, dtype="<i2").astype(np.float64)
L = x[0::2]; R = x[1::2]
S = (L+R)/2; D = (L-R)/2
P("frames", len(L))
for nm, sig in (("S", S), ("D", D)):
    nfft = 1 << 16
    # average Welch spectrum
    acc = np.zeros(nfft//2+1)
    cnt = 0
    for s in range(0, len(sig)-nfft, nfft//2):
        acc += np.abs(np.fft.rfft(sig[s:s+nfft] * np.hanning(nfft)))**2
        cnt += 1
        if cnt >= 40: break
    acc /= cnt
    fr = np.fft.rfftfreq(nfft, 1/48000.0)
    tot = acc[1:].sum()
    P(nm, "band energy fraction (of non-DC total):")
    edges = [0,100,200,400,800,1600,3200,4800,6400,8000,10000,12000,16000,20000,24000]
    for a, b in zip(edges[:-1], edges[1:]):
        m = (fr >= a) & (fr < b)
        P("    %5d-%5d Hz : %8.3f%%  meanpow=%.3e" % (a, b, 100*acc[m].sum()/tot, acc[m].mean()))
    # exact zero test in high band
    P(nm, "samples exactly zero:", int((sig == 0).sum()), "/", len(sig))
    hf = np.abs(np.fft.rfft(sig[:1<<20] * np.hanning(1<<20)))
    hfr = np.fft.rfftfreq(1<<20, 1/48000.0)
    for lo in (6000, 8000, 10000, 12000, 16000, 20000):
        m = (hfr >= lo) & (hfr < lo+1000)
        P("    max|X| %d-%d Hz = %.4g" % (lo, lo+1000, hf[m].max()))

open(VS + "/_audit2.txt", "w").write("\n".join(out))
