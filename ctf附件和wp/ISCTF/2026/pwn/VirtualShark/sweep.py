#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# sweep.py -- exhaustive low-risk sweep on the verified wav
import numpy as np, struct, math, itertools, collections
VS = "/home/zerotwo/isctf4/vs"
out = []
def P(*a):
    s = " ".join(str(x) for x in a); out.append(s); print(s, flush=True)

MAG = [b"ISCTF", b"ISCTF{", b"flag{", b"CTF{", b"PK\x03\x04", b"\x89PNG", b"GIF89a",
       b"%PDF", b"\x1f\x8b\x08", b"7z\xbc\xaf", b"Rar!", b"BZh9", b"\x7fELF", b"UklGR"]

raw = np.fromfile(VS + "/out2.wav", dtype='<i2')[22:]
L = raw[0::2].astype(np.int64); R = raw[1::2].astype(np.int64)
n = L.shape[0]; FS = 48000
P("frames", n)
P("len %d  factor: n/1152=%.3f n/8003=%.3f n/3=%.3f" % (n, n/1152, n/8003, n/3))

# ---------- 0) raw container search ----------
P("\n=== 0) raw ISCTF in pcapng / wav ===")
pd = open(VS + "/chal.pcapng", "rb").read()
wd = open(VS + "/out2.wav", "rb").read()
for nm, d in (("pcapng", pd), ("out2.wav", wd)):
    P("  %s: ISCTF count %d ; b'flag{' %d ; b'ISCTF{' %d" % (
        nm, d.count(b"ISCTF"), d.count(b"flag{"), d.count(b"ISCTF{")))

# ---------- 1) bit-plane ASCII sweep ----------
P("\n=== 1) bit-plane sweep (5 views x 16 planes x 8 align x 2 order) ===")
views = {
    "L": L, "R": R, "S": (L + R) >> 1, "D": (L - R), "X": (L ^ R),
    "absD": np.abs(L - R),
}
best = []
for vn, v in views.items():
    vv = v & 0xFFFF
    for b in range(16):
        bits = ((vv >> b) & 1).astype(np.uint8)
        for order in ("msb", "lsb"):
            for align in range(8):
                bb = bits[align:]
                m = (bb.size // 8) * 8
                pk = np.packbits(bb[:m], bitorder=('big' if order == 'msb' else 'little'))
                s = pk.tobytes()
                hits = [x.decode('latin1') for x in MAG if x in s]
                pr = sum(1 for c in s if 32 <= c < 127) / max(len(s), 1)
                if hits:
                    P("  HIT %-4s b%02d %s al%d -> %s (printable %.3f)" % (vn, b, order, align, hits, pr))
                if pr > 0.55:
                    best.append((pr, vn, b, order, align, len(s)))
best.sort(reverse=True)
P("  top printable-ratio streams: %s" % [(round(a,3), b, c, d, e, f) for a,b,c,d,e,f in best[:10]])
P("  (random bytes give printable ~0.39)")

# ---------- 2) stereo word views ----------
P("\n=== 2) 32-bit stereo word views ===")
for nm, arr in (("L||R be", np.stack([L & 0xFFFF, R & 0xFFFF], 1).astype(np.uint16)),
                ("R||L be", np.stack([R & 0xFFFF, L & 0xFFFF], 1).astype(np.uint16))):
    s = arr.astype('>u2').tobytes()
    P("  %s: %d bytes printable %.3f hits %s" % (nm, len(s),
      sum(1 for c in s if 32 <= c < 127)/len(s), [x for x in MAG if x in s]))

# ---------- 3) periodicity ----------
P("\n=== 3) exact period / repetition ===")
S = ((L + R) >> 1)
sm = S.astype(np.float64)
for k in (2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 96, 128, 160, 192, 256, 480, 960, 1024, 1600, 4800):
    a = sm[:len(sm)-k]; b = sm[k:]
    r = float(np.dot(a, b) / (np.linalg.norm(a)*np.linalg.norm(b)+1e-12))
    eq = float((S[:len(S)-k] == S[k:]).mean())
    P("  lag %4d (%6.2f ms): corr %+.4f  exact-equal %.6f" % (k, k/FS*1000, r, eq))
a = np.abs(np.diff(sm))
for k in (2, 3, 4):
    b2 = np.abs(sm[k:] - sm[:len(sm)-k])
    P("  mean|s[i+%d]-s[i]| / mean|s[i+1]-s[i]| = %.4f" % (k, b2.mean()/a.mean()))

# ---------- 4) LSB transition independence (LSB-replacement detector) ----------
P("\n=== 4) LSB transition independence ===")
for nm, v in (("L", L), ("R", R), ("S", S), ("D", L-R)):
    b0 = (v & 1).astype(np.int8); b1 = ((v >> 1) & 1).astype(np.int8)
    p0 = (np.diff(b0) != 0).mean()
    p1 = (np.diff(b1) != 0).mean()
    same = ((np.diff(b0) != 0) == (np.diff(b1) != 0)).mean()
    P("  %-2s P(bit0 flips)=%.6f P(bit1 flips)=%.6f  agree=%.6f" % (nm, p0, p1, same))
P("  (LSB replacement => agree ~0.5, P(bit0 flips) ~0.5)")

# ---------- 5) gaussianity of the low bits ----------
P("\n=== 5) low-bit distribution vs uniform ===")
for nm, v in (("L", L), ("R", R), ("D", L-R), ("S", S)):
    for bits in (2, 3, 4, 8):
        m = v & ((1 << bits)-1)
        c = np.bincount(m, minlength=1 << bits).astype(np.float64)
        e = c.mean()
        chi = float(((c-e)**2/e).sum())
        P("  %-2s low%d chi2=%10.1f  df=%3d  chi2/df=%6.3f  min/max count %d/%d" % (
            nm, bits, chi, (1 << bits)-1, chi/((1 << bits)-1), c.min(), c.max()))

# ---------- 6) 2D reshape preview ----------
P("\n=== 6) reshape factorizations ===")
f = []
for w in range(64, 4001):
    if n % w == 0: f.append((w, n//w))
P("  exact divisors w in [64,4000]: %s" % f)
P("  9219456 = %s" % ([p for p in (128, 9, 53, 151)],))

open(VS + "/_sweep.txt", "w").write("\n".join(out))
print("done")
