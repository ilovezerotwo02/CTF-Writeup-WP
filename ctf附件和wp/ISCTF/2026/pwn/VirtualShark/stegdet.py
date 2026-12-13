#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# stegdet.py -- standard stego detectors applied to the *fixed* wav:
#  1) full bit-plane map of L, R, L-R, S
#  2) sign(L-R) run lengths  (classic 2-channel comparison stego)
#  3) cepstrum echo-hiding detection
#  4) block-FFT phase-coding detection
#  5) in-band (0-3600Hz) spectral flatness  -> is it noise or speech?
import numpy as np, struct, math, zlib
VS = "/home/zerotwo/isctf4/vs"
out = []
def P(*a):
    s = " ".join(str(x) for x in a); out.append(s); print(s, flush=True)

raw = np.fromfile(VS + "/out2.wav", dtype='<i2')[22:]
L = raw[0::2].astype(np.int64); R = raw[1::2].astype(np.int64)
n = L.shape[0]; FS = 48000
P("frames", n)

# ---------- 1) bit planes ----------
P("\n=== 1) bit-plane p(1) and entropy ===")
def planes(x, label, bits=16):
    row = []
    for b in range(bits):
        p = ((x >> b) & 1).mean()
        h = 0.0 if p in (0.0, 1.0) else -(p*math.log2(p)+(1-p)*math.log2(1-p))
        row.append((b, p, h))
    P(label)
    P("   " + " ".join("b%02d p=%.4f h=%.4f" % t for t in row))
    return row
planes(L, "L")
planes(R, "R")
planes(L - R, "L-R (raw diff, 18-bit range)")
planes((L + R) >> 1, "S=(L+R)>>1")

P("\n=== 1b) L vs R bit equality ===")
for b in range(4):
    eq = (((L >> b) & 1) == ((R >> b) & 1)).mean()
    P("  bit%d  P(equal) = %.6f" % (b, eq))

P("\n=== 1c) is L-R a multiple of small k? ===")
d = L - R
for k in (1, 2, 4, 8, 16, 32, 64):
    P("  (L-R) %% %2d == 0 : %.6f" % (k, (d % k == 0).mean()))

# ---------- 2) sign(L-R) runs ----------
P("\n=== 2) sign(L-R) run-length (classic 2-ch comparison stego) ===")
sg = (L > R).astype(np.int8)
P("P(L>R) = %.6f" % sg.mean())
chg = np.where(np.diff(sg) != 0)[0] + 1
runs = np.diff(np.concatenate(([0], chg, [len(sg)])))
vals, cts = np.unique(runs, return_counts=True)
P("runs %d ; min %d max %d median %d mean %.3f" % (len(runs), runs.min(), runs.max(), int(np.median(runs)), runs.mean()))
o = np.argsort(cts)[::-1][:20]
P("top20 run lens: " + ", ".join("%d:%d" % (vals[i], cts[i]) for i in o))
P("  (payload-per-sample => median run ~2 ; payload-per-block => runs cluster on block size)")

# ---------- 3) cepstrum echo detection ----------
P("\n=== 3) cepstrum (echo hiding) ===")
NW = 4096; HOP = 2048
for nm, x in (("S", ((L+R)>>1).astype(np.float64)), ("D", d.astype(np.float64))):
    acc = np.zeros(NW//2+1); cnt = 0
    for s0 in range(0, n-NW, HOP*8):
        seg = x[s0:s0+NW] * np.hanning(NW)
        X = np.fft.rfft(seg)
        acc += np.log(np.abs(X)+1e-9); cnt += 1
    ceps = np.fft.irfft(acc/cnt)
    q = np.arange(20, 2000)
    top = q[np.argsort(ceps[q])[::-1][:12]]
    P("  %s real-cepstrum top12 quefrency (samples): %s" % (nm, [(int(t), round(float(ceps[t]),4)) for t in top]))
    P("  %s  => quefrency time: %s ms" % (nm, [round(int(t)/FS*1000, 3) for t in top]))

# ---------- 4) phase coding ----------
P("\n=== 4) block-FFT phase coding ===")
NW2 = 1024; HOP2 = NW2
for nm, x in (("S", ((L+R)>>1).astype(np.float64)),):
    frames = []
    for s0 in range(0, n-NW2, HOP2):
        frames.append(np.fft.rfft(x[s0:s0+NW2]))
    Fp = np.array(frames)
    ph = np.angle(Fp)
    P("  %s frames %d bins %d" % (nm, Fp.shape[0], Fp.shape[1]))
    # phase difference between consecutive frames for low bins
    for b in (1, 2, 3, 5, 8, 13, 21, 34):
        dd = np.diff(np.unwrap(ph[:, b]))
        P("    bin%2d: phase-diff mean %.4f std %.4f  mod(pi) hist(2): %s" % (
            b, dd.mean(), dd.std(),
            np.histogram(np.mod(dd, np.pi), bins=2, range=(0, np.pi))[0].tolist()))
    # count how many bins have phase nearly constant (would indicate quantization)
    m = np.abs(ph[:, :40]).mean(axis=0)
    P("    mean |phase| per bin 0..39: %s" % np.round(m, 3).tolist())

# ---------- 5) in-band flatness ----------
P("\n=== 5) spectral flatness in band (is it noise?) ===")
NW3 = 8192
for nm, x in (("L", L.astype(np.float64)), ("S", ((L+R)>>1).astype(np.float64)), ("D", d.astype(np.float64))):
    for lo, hi in ((0, 1000), (100, 3600), (200, 8000), (3300, 8000)):
        acc = np.zeros(NW3//2+1); cnt = 0
        for s0 in range(0, n-NW3, NW3*20):
            seg = x[s0:s0+NW3]*np.hanning(NW3)
            X = np.abs(np.fft.rfft(seg))**2
            acc += X; cnt += 1
        acc /= cnt
        f = np.fft.rfftfreq(NW3, 1.0/FS)
        k = (f >= lo) & (f < hi)
        v = acc[k] + 1e-30
        flat = math.exp(np.mean(np.log(v)))/np.mean(v)
        # also estimate noise-excitation: how many harmonics visible
        P("  %-2s %5d-%5d Hz  flatness %.5f   mean %.3e  max/mean %.1f" % (
            nm, lo, hi, flat, v.mean(), v.max()/v.mean()))

open(VS + "/_stegdet.txt", "w").write("\n".join(out))
print("done")
