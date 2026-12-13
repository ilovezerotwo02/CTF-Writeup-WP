#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# probe_h.py -- waveform-as-image + sample lattice / level analysis on the FIXED wav
import numpy as np, zlib, struct, sys, math
VS = "/home/zerotwo/isctf4/vs"
out = []
def P(*a):
    s = " ".join(str(x) for x in a); out.append(s); print(s, flush=True)

def write_png(path, img):
    img = np.ascontiguousarray(img.astype(np.uint8))
    h, w = img.shape[:2]
    if img.ndim == 2:
        img = np.stack([img]*3, axis=2)
    raw = b"".join(b"\x00" + img[y].tobytes() for y in range(h))
    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 6))
           + chunk(b"IEND", b""))
    open(path, "wb").write(png)

raw = np.fromfile(VS + "/out2.wav", dtype='<i2')[22:]
L = raw[0::2].astype(np.int32); R = raw[1::2].astype(np.int32)
n = L.shape[0]
P("frames", n)
H = (L - R).astype(np.int64)
S = (L + R).astype(np.int64)   # int, 2x mid
P("L range", L.min(), L.max(), "L distinct", np.unique(L).size)
P("R range", R.min(), R.max(), "R distinct", np.unique(R).size)
P("H range", H.min(), H.max(), "H distinct", np.unique(H).size)
P("S range", S.min(), S.max(), "S distinct", np.unique(S).size)

# lattice: gcd of differences
def gcdn(v):
    g = 0
    for x in np.unique(np.abs(v))[:200000]:
        g = math.gcd(g, int(x))
        if g == 1: break
    return g
for nm, v in (("L", L), ("R", R), ("H", H), ("S", S)):
    P("%s gcd(|values|) = %d" % (nm, gcdn(v)))

# top values
for nm, v in (("L", L), ("H", H), ("S", S)):
    u, c = np.unique(v, return_counts=True)
    o = np.argsort(c)[::-1][:15]
    P("%s top15 values: %s" % (nm, ", ".join("%d:%d" % (u[i], c[i]) for i in o)))

# ---- periodicity of S via FFT autocorr ----
x = S.astype(np.float64); x = x - x.mean()
N = 1 << int(np.ceil(np.log2(len(x))))
F = np.fft.rfft(x, N)
ac = np.fft.irfft(F * np.conj(F), N)[:200000]
ac /= ac[0]
top = np.argsort(ac[1:200000])[::-1][:20] + 1
P("S autocorr top20 lags:", [(int(t), round(float(ac[t]), 4)) for t in sorted(top)])

# ---- silence segment map ----
z = (np.abs(L) <= 1) & (np.abs(R) <= 1)
runs = []
cur = 0
for i in range(0, n):
    if z[i]:
        cur += 1
    else:
        if cur >= 200: runs.append((i - cur, cur))
        cur = 0
if cur >= 200: runs.append((n - cur, cur))
P("silent runs >=200 frames:", len(runs))
for s0, ln in runs[:40]:
    P("   start %9d  len %7d  t=%.3f-%.3f s" % (s0, ln, s0/48000.0, (s0+ln)/48000.0))

# ---- oscillogram: min/max envelope, full file, 4000 px ----
def envelope(x, W):
    per = len(x) // W
    a = x[:per*W].reshape(W, per)
    lo = a.min(axis=1); hi = a.max(axis=1)
    return lo, hi
W = 4000
for nm, v in (("L", L), ("H", H), ("S", S)):
    lo, hi = envelope(v, W)
    img = np.full((600, W, 3), 0, np.uint8)
    yy = np.arange(600)
    center, scale = 300, 300.0/max(abs(lo).max(), abs(hi).max())
    for xx in range(W):
        y0 = int(center - hi[xx]*scale); y1 = int(center - lo[xx]*scale)
        y0 = max(0, min(599, y0)); y1 = max(0, min(599, y1))
        if y1 >= y0:
            img[y0:y1+1, xx] = 255
        else:
            img[y1:y0+1, xx] = 255
    write_png(VS + "/OSC_%s_full.png" % nm, img)
    P("wrote OSC_%s_full.png" % nm)

# ---- zoomed oscillograms at 1 sample = 1 px, several windows ----
for t0 in (0.0, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0, 60.0, 90.0, 120.0, 150.0, 180.0, 191.0):
    s0 = int(t0*48000)
    W = 2400
    seg = L[s0:s0+W*1]
    if len(seg) < W: continue
    img = np.zeros((500, W, 3), np.uint8)
    for xx in range(W):
        y = int(250 - seg[xx]*250.0/32768.0)
        y = max(0, min(499, y))
        img[y, xx] = 255
    write_png(VS + "/OSCz_L_%05.1fs.png" % t0, img)

open(VS + "/_probe_h.txt", "w").write("\n".join(out))
print("done")
