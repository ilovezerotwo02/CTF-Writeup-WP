#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# hid1.py -- treat H = L-R as a possibly MODULATED data channel (FSK/ASK),
# not as generic stego. Identify modulation by instantaneous frequency.
import numpy as np, struct, zlib, sys

VS = "/home/zerotwo/isctf4/vs"
out = []
def P(*a):
    s = " ".join(str(x) for x in a); out.append(s); print(s, flush=True)

raw = np.fromfile(VS + "/out2.wav", dtype='<i2')
P("total int16 samples:", raw.shape[0])
raw = raw[22:]                      # skip 44-byte RIFF header
P("after header:", raw.shape[0], "frames:", raw.shape[0] // 2)
L = raw[0::2].astype(np.float64)
R = raw[1::2].astype(np.float64)
n = L.shape[0]
P("L", L.shape, "R", R.shape)

H = L - R
S = (L + R) / 2.0
for nm, v in (("L", L), ("R", R), ("S", S), ("H=L-R", H)):
    P("%-6s rms %9.2f  maxabs %9.1f  zero-frac %.5f" % (nm, np.sqrt(np.mean(v*v)), np.max(np.abs(v)), np.mean(v == 0)))

FS = 48000

def bp(x, lo, hi, fs=FS):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1.0/fs)
    X[(f < lo) | (f > hi)] = 0.0
    return np.fft.irfft(X, len(x))

def instfreq(x, fs):
    N = len(x)
    X = np.fft.fft(x)
    h = np.zeros(N)
    if N % 2 == 0:
        h[0] = 1; h[N//2] = 1; h[1:N//2] = 2
    else:
        h[0] = 1; h[1:(N+1)//2] = 2
    a = np.fft.ifft(X * h)
    ph = np.unwrap(np.angle(a))
    fi = np.diff(ph) / (2*np.pi) * fs
    return fi, np.abs(a)

DEC = 4
FSD = FS // DEC

def analyze(name, x):
    P("\n=========== %s ===========" % name)
    y = bp(x, 150.0, 2500.0)
    y = y[::DEC]
    P("decimated to", y.shape[0], "samples @", FSD, "Hz ; rms", round(float(np.sqrt(np.mean(y*y))), 2))
    fi, env = instfreq(y, FSD)
    P("env: max %.1f  p50 %.1f  p90 %.1f  p99 %.1f" % (env.max(), np.percentile(env,50), np.percentile(env,90), np.percentile(env,99)))
    for thr in (0.02, 0.05, 0.10, 0.20):
        m = env[:-1] > thr*env.max()
        P("  env>%4.2f*max : %8d samples (%.2f%%)" % (thr, int(m.sum()), 100.0*m.sum()/len(m)))
    # weighted instantaneous frequency histogram
    m = env[:-1] > 0.10*env.max()
    P("  selected %d samples for freq hist" % int(m.sum()))
    if m.sum() > 1000:
        w = env[:-1][m]; f = fi[m]
        edges = np.arange(150, 2550, 20)
        hh, _ = np.histogram(f, bins=edges, weights=w)
        top = np.argsort(hh)[::-1][:25]
        P("  --- inst-freq histogram top25 (20Hz bins, amp-weighted) ---")
        for t in top:
            P("    %5d-%5d Hz : %14.0f" % (edges[t], edges[t+1], hh[t]))
        P("  freq percentiles: p05 %.1f p25 %.1f p50 %.1f p75 %.1f p95 %.1f" % tuple(np.percentile(f,[5,25,50,75,95])))
    # per-1s mean inst freq, to see whether structure is bursty
    P("  --- per-4s window: rms / meanInstF / stdInstF ---")
    seg = 4*FSD
    for k in range(0, len(fi)-seg, seg):
        blk_f = fi[k:k+seg]; blk_e = env[k:k+seg]
        sel = blk_e > 0.10*env.max()
        if sel.sum() < 10:
            P("    t=%3ds  (silent)" % (k//FSD)); continue
        P("    t=%3ds  rmsEn %7.1f  meanF %7.1f  stdF %6.1f  n%7d" % (
            k//FSD, np.sqrt(np.mean(blk_e**2)), blk_f[sel].mean(), blk_f[sel].std(), int(sel.sum())))
    return y, fi, env

Hd, fiH, envH = analyze("H = L-R (side channel)", H)
Sd, fiS, envS = analyze("S = (L+R)/2 (mid channel)", S)

# ---- 2-level slicer + run-length analysis on H ----
P("\n=========== H slicer / run-length ===========")
m = envH[:-1] > 0.15*envH.max()
if m.sum() > 10000:
    f = fiH[m]
    med = np.median(f)
    P("median inst freq (active) = %.1f Hz" % med)
    hi = fiH > med
    # run-length on full sequence, but only count runs fully inside active region
    act = envH[:-1] > 0.15*envH.max()
    idx = np.where(act)[0]
    lo_i, hi_i = idx[0], idx[-1]
    seq = hi[lo_i:hi_i+1]
    P("active span samples %d..%d (%.2f s .. %.2f s)" % (lo_i, hi_i, lo_i/FSD, hi_i/FSD))
    chg = np.diff(seq.astype(np.int8))
    edges = np.where(chg != 0)[0] + 1
    runs = np.diff(np.concatenate(([0], edges, [len(seq)])))
    P("runs:", len(runs), "min", runs.min(), "max", runs.max(), "median", int(np.median(runs)))
    vals, cnts = np.unique(runs, return_counts=True)
    order = np.argsort(cnts)[::-1][:30]
    P("--- top30 run lengths (samples @ %d Hz) -> implied baud ---" % FSD)
    for o in order:
        P("    len %5d  count %6d   baud=%8.2f" % (vals[o], cnts[o], FSD/vals[o]))

open(VS + "/_hid1.txt", "w").write("\n".join(out))
print("done")
