#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# decisive.py -- A) chunk-seam discontinuity test  B) LSB-replacement statistics
#                C) all 16 bit-plane entropy  D) cross-correlation L vs R over lags
import numpy as np, struct, math
VS = "/home/zerotwo/isctf4/vs"
out = []
def P(*a):
    s = " ".join(str(x) for x in a); out.append(s); print(s, flush=True)

raw = np.fromfile(VS + "/out2.wav", dtype='<i2')[22:]
L = raw[0::2].astype(np.float64); R = raw[1::2].astype(np.float64)
n = L.shape[0]; FS = 48000
BODY = 52683
P("frames", n)

# ---------- A) seam test at exact chunk boundaries ----------
P("\n=== A) chunk-seam discontinuity (boundary at byte %d, frame %.2f) ===" % (BODY, BODY/4.0))
d = np.abs(np.diff(L))
d0 = np.median(d)
P("median |dL| = %.1f" % d0)
spikes = []
for i in range(1, 700):
    fb = i * BODY / 4.0
    k = int(round(fb))
    if k < 4 or k > n-4: continue
    local = np.median(d[max(0,k-200):k+200])
    v = d[k]
    spikes.append((i, fb, v, v/(local+1e-9)))
r = np.array([s[3] for s in spikes])
P("seam ratio: median %.2f  p90 %.2f  p99 %.2f  max %.2f  (index of max: %d)" % (
    np.median(r), np.percentile(r,90), np.percentile(r,99), r.max(), spikes[int(np.argmax(r))][0]))
P("seams with ratio>8 : %s" % [(i, round(fb,1), round(v,0), round(rr,1)) for i,fb,v,rr in spikes if rr>8][:10])
P("-> if order were a scrambled re-assembly, every seam would be a huge click")

# ---------- B) LSB replacement statistics ----------
P("\n=== B) LSB-replacement (RS/chi2) test ===")
for nm, x in (("L", L), ("R", R), ("D=(L-R)", (L-R)/2.0), ("S=(L+R)/2", (L+R)/2.0)):
    v = np.round(x).astype(np.int64)
    vmin, vmax = v.min(), v.max()
    cnt = np.bincount((v - vmin).astype(np.int64), minlength=vmax-vmin+1).astype(np.float64)
    # pair (2k,2k+1) in shifted coordinates
    even = cnt[0::2]; odd = np.zeros_like(even); m = min(len(even), len(odd))
    odd = np.zeros(len(even)); odd[:min(len(cnt)//2, len(even))] = cnt[1::2][:len(odd)]
    L2 = min(len(even), len(odd))
    e2 = even[:L2]; o2 = odd[:L2]
    sel = (e2 + o2) > 200
    e2 = e2[sel]; o2 = o2[sel]
    chi = float(np.sum((e2 - o2)**2 / (e2 + o2 + 1e-9)))
    dfree = len(e2)
    P("%-10s pairs=%5d  chi2=%12.1f  chi2/pair=%7.3f   sum(even)=%.3e sum(odd)=%.3e  odd/even=%.5f" % (
        nm, dfree, chi, chi/max(dfree,1), e2.sum(), o2.sum(), o2.sum()/e2.sum()))
P("  (LSB replacement forces odd/even -> 1.000 and chi2/pair -> 1.0)")

# ---------- C) all 16 bit-plane entropy ----------
P("\n=== C) bit-plane entropy (16 planes) ===")
for nm, x in (("L", L.astype(np.int64) & 0xFFFF), ("R", R.astype(np.int64) & 0xFFFF),
              ("D", (np.round((L-R)/2.0).astype(np.int64)) & 0xFFFF)):
    row = []
    for b in range(16):
        bits = (x >> b) & 1
        p = bits.mean()
        if p <= 0 or p >= 1: h = 0.0
        else: h = -(p*math.log2(p) + (1-p)*math.log2(1-p))
        row.append("b%02d:%.4f(p%.3f)" % (b, h, p))
    P(nm + " " + " ".join(row))

# ---------- D) cross-correlation L vs R ----------
P("\n=== D) cross-correlation corr(L[t], R[t+lag]) ===")
for t0 in (0, 20, 60, 100, 140, 180):
    s0 = t0*FS; W = 1 << 18
    if s0+W > n: W = n-s0
    a = L[s0:s0+W].copy(); b = R[s0:s0+W].copy()
    a -= a.mean(); b -= b.mean()
    a /= np.linalg.norm(a); b /= np.linalg.norm(b)
    N = 1 << int(np.ceil(np.log2(2*W)))
    cc = np.fft.irfft(np.fft.rfft(b, N) * np.conj(np.fft.rfft(a, N)), N)
    cc = np.concatenate((cc[-(W-1):], cc[:W]))
    lags = np.arange(-(W-1), W)
    top = np.argsort(cc)[::-1][:6]
    P("t=%3ds  peak lag %d val %.5f | top6: %s" % (
        t0, lags[top[0]], cc[top[0]],
        ", ".join("lag%d:%.4f" % (lags[t], cc[t]) for t in top)))

# ---------- E) global silence structure: exact zeros in L/R ----------
P("\n=== E) zero-sample structure ===")
zl = (raw[0::2] == 0); zr = (raw[1::2] == 0)
P("L zeros %d (%.4f%%)  R zeros %d (%.4f%%)  both %d" % (
    zl.sum(), 100.0*zl.mean(), zr.sum(), 100.0*zr.mean(), (zl & zr).sum()))
P("L zero but R nonzero: %d ; R zero but L nonzero: %d" % ((zl & ~zr).sum(), (zr & ~zl).sum()))

open(VS + "/_decisive.txt", "w").write("\n".join(out))
print("done")
