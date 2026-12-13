#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# rate16k.py -- decisive: is the signal exactly bandlimited <8kHz (=> upsampled from 16k)?
#               and does the 16k-decimated domain show LSB / magic structure that the
#               48k domain hides behind interpolation?
import numpy as np, struct, math
VS = "/home/zerotwo/isctf4/vs"
out = []
def P(*a):
    s = " ".join(str(x) for x in a); out.append(s); print(s, flush=True)

raw = np.fromfile(VS + "/out2.wav", dtype='<i2')[22:]
L = raw[0::2].astype(np.int64); R = raw[1::2].astype(np.int64)
n = L.shape[0]; FS = 48000
P("frames", n)
S = (L + R) >> 1
D = L - R

# ---------- 1) exact bandlimit check ----------
P("\n=== 1) exact bandlimit (FFT 48k, bins above 8kHz) ===")
for nm, x in (("L", L.astype(np.float64)), ("D", D.astype(np.float64)), ("S", S.astype(np.float64))):
    N = 1 << 19
    tot = 0.0; hi = 0.0; nz = 0; hiz = 0
    nb = 0
    for s0 in range(0, n-N, N//2):
        seg = x[s0:s0+N] * np.hanning(N)
        X = np.abs(np.fft.rfft(seg))**2
        f = np.fft.rfftfreq(N, 1.0/FS)
        lo = X[f <= 7900].sum(); hh = X[f >= 8100].sum()
        tot += lo + hh; hi += hh
        hiz += int((X[f >= 8100] == 0.0).sum()); nb += int((f >= 8100).sum())
    P("  %-2s energy above 8.1kHz = %.8f%%   exactly-zero bins above: %.4f%%" % (nm, 100.0*hi/tot, 100.0*hiz/nb))

# ---------- 2) pitch search ----------
P("\n=== 2) pitch: normalized autocorr of S over lag 100..1200 ===")
for t0 in (5, 30, 60, 100, 150):
    s0 = t0*FS; W = 1 << 15
    x = S[s0:s0+W].astype(np.float64); x -= x.mean()
    x /= np.linalg.norm(x)
    N = 1 << 17
    cc = np.fft.irfft(np.abs(np.fft.rfft(x, N))**2, N)[:1200]
    seg = cc[100:1200]
    j = int(np.argmax(seg)) + 100
    P("  t=%3ds  best lag %4d (%.1f Hz) corr %.4f | corr@lag686(70Hz) %.4f  corr@lag600(80Hz) %.4f" % (
        t0, j, FS/j, cc[j], cc[686], cc[600]))

# ---------- 3) 16k decimation: every-3rd vs box-average ----------
P("\n=== 3) build 16k views and test LSB / entropy ===")
m = n - n % 3
def every3(x): return x[:m].reshape(-1, 3)[:, 0]
def box3(x):   return (x[:m].reshape(-1, 3).astype(np.int64).sum(axis=1) / 3.0)

for dn, fn in (("every3", every3), ("box3", box3)):
    P(" -- %s --" % dn)
    for nm, x in (("L", L), ("R", R), ("S", S), ("D", D), ("absD", np.abs(D))):
        y = fn(x)
        yi = y if y.dtype != np.float64 else np.round(y)
        yi = yi.astype(np.int64)
        b0 = (yi & 1).astype(np.float64)
        p0 = b0.mean()
        h0 = -(p0*math.log2(p0) + (1-p0)*math.log2(1-p0)) if 0 < p0 < 1 else 0.0
        # LSB transition independence
        tr = (np.diff(yi & 1) != 0).mean()
        tr1 = (np.diff((yi >> 1) & 1) != 0).mean()
        # low2 chi2
        c = np.bincount(yi & 3, minlength=4).astype(np.float64); e = c.mean()
        chi = float(((c-e)**2/e).sum())
        P("    %-5s n=%8d p(b0)=%.5f h0=%.5f  flip0=%.5f flip1=%.5f  low2chi2=%.2f" % (
            nm, len(yi), p0, h0, tr, tr1, chi))
        # magic scan on bit planes
        for b in (0, 1, 2, 3):
            bits = ((yi >> b) & 1).astype(np.uint8)
            for order in ("msb", "lsb"):
                bb = bits if order == "msb" else bits
                mm = (bb.size//8)*8
                pk = np.packbits(bb[:mm], bitorder=order).tobytes()
                for mag in (b"ISCTF", b"flag{", b"CTF{", b"PK\x03\x04", b"\x89PNG"):
                    k = pk.find(mag)
                    if k >= 0:
                        P("      *** HIT %s b%d %s off=%d %s ctx=%r" % (nm, b, order, k, mag, pk[max(0,k-16):k+48]))

# ---------- 4) is there a 3-phase structure? ----------
P("\n=== 4) 3-phase analysis: are L[3i], L[3i+1], L[3i+2] distinguishable? ===")
for p in range(3):
    y = L[p:m:3]
    P("  phase%d rms %.1f  mean %.2f  distinct %d" % (p, np.sqrt(np.mean(y.astype(float)**2)), y.mean(), len(np.unique(y))))
# cross-phase exact differences
a0 = L[0:m:3]; a1 = L[1:m:3]; a2 = L[2:m:3]
P("  corr(p0,p1)=%.4f corr(p1,p2)=%.4f" % (
    np.corrcoef(a0.astype(float), a1.astype(float))[0,1],
    np.corrcoef(a1.astype(float), a2.astype(float))[0,1]))

open(VS + "/_rate16k.txt", "w").write("\n".join(out))
print("done")
