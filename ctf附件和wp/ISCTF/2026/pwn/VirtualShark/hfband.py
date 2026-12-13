#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# hfband.py -- the 8.1-24 kHz band carries 1.7-4.2% of energy (NOT zero). That band is a
#              classic stego carrier. Render it with per-band gain and test its statistics.
import numpy as np, struct, zlib, math
VS = "/home/zerotwo/isctf4/vs"
out = []
def P(*a):
    s = " ".join(str(x) for x in a); out.append(s); print(s, flush=True)

def write_png(path, img):
    img = np.ascontiguousarray(img.astype(np.uint8))
    if img.ndim == 2: img = np.stack([img]*3, 2)
    h, w = img.shape[:2]
    raw = b"".join(b"\x00" + img[y].tobytes() for y in range(h))
    def ch(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n"
        + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
        + ch(b"IDAT", zlib.compress(raw, 6)) + ch(b"IEND", b""))

raw = np.fromfile(VS + "/out2.wav", dtype='<i2')[22:]
L = raw[0::2].astype(np.float64); R = raw[1::2].astype(np.float64)
n = L.shape[0]; FS = 48000
S = (L+R)/2.0; D = (L-R)/2.0

# ---------- 1) precise HF energy profile in 500 Hz steps ----------
P("=== HF energy profile (500Hz steps, % of total) ===")
N = 1 << 16
win = np.hanning(N)
acc = np.zeros(N//2+1); cnt = 0
for s0 in range(0, n-N, N*8):
    for nm, x in ():
        pass
    seg = S[s0:s0+N]*win
    acc += np.abs(np.fft.rfft(seg))**2; cnt += 1
acc /= cnt
f = np.fft.rfftfreq(N, 1.0/FS)
tot = acc.sum()
for lo in range(0, 24000, 500):
    k = (f >= lo) & (f < lo+500)
    P("  %5d-%5d Hz : %9.6f%%" % (lo, lo+500, 100.0*acc[k].sum()/tot))

# ---------- 2) HF vs LF amplitude, and is HF noise-like? ----------
P("\n=== HF band character (S and D) ===")
def band_energy(x, lo, hi):
    X = np.fft.rfft(x); fq = np.fft.rfftfreq(len(x), 1.0/FS)
    X[(fq < lo) | (fq > hi)] = 0
    return np.fft.irfft(X, len(x))
for nm, x in (("S", S), ("D", D)):
    for lo, hi in ((0,8000), (8100,12000), (12000,16000), (16000,20000), (20000,24000)):
        y = band_energy(x, lo, hi)
        rms = np.sqrt(np.mean(y**2))
        # kurtosis: noise ~3, tonal low
        yy = y - y.mean(); v = np.mean(yy**2)
        kur = np.mean(yy**4)/(v*v+1e-30)
        P("  %-2s %5d-%5d: rms %10.2f  kurtosis %6.2f" % (nm, lo, hi, rms, kur))

# ---------- 3) render HF spectrograms with per-column normalization ----------
P("\n=== rendering HF spectrograms ===")
def spec(x, lo, hi, nw=2048, hop=1024, tw=3000, name="x.png", pct=99.0):
    win = np.hanning(nw)
    frames = []
    for s0 in range(0, n-nw, hop):
        frames.append(np.abs(np.fft.rfft(x[s0:s0+nw]*win)))
    F = np.array(frames).T
    fr = np.fft.rfftfreq(nw, 1.0/FS)
    k = (fr >= lo) & (fr <= hi)
    F = F[k]
    F = 20*np.log10(F + 1e-9)
    # per-row normalization so each frequency bin uses full dynamic range
    mu = np.median(F, axis=1, keepdims=True)
    sd = np.percentile(F, pct, axis=1)[:, None] - mu
    G = np.clip((F - mu) / (sd + 1e-9), 0, 1)
    img = (G*255).astype(np.uint8)[::-1]
    idx = np.linspace(0, img.shape[1]-1, tw).astype(int)
    img = img[:, idx]
    write_png(VS + "/" + name, img)
    P("  wrote %s  %s  (band %.0f-%.0f Hz, per-bin normalized)" % (name, img.shape, lo, hi))

spec(S, 8100, 20000, name="HF_S_perbin.png")
spec(D, 8100, 20000, name="HF_D_perbin.png")
spec(L, 8100, 20000, name="HF_L_perbin.png")
spec(S, 0, 8000, name="LF_S_perbin.png")
spec(D, 0, 8000, name="LF_D_perbin.png")

# ---------- 4) HF band: envelope vs time, and burst detection ----------
P("\n=== HF burst structure (S, 8.1-16k) ===")
y = band_energy(S, 8100, 16000)
hop = 480
e = np.array([np.sqrt(np.mean(y[i:i+hop]**2)) for i in range(0, n-hop, hop)])
P("  windows %d (10ms)  p50 %.1f p90 %.1f p99 %.1f max %.1f" % (e.size,
  np.percentile(e,50), np.percentile(e,90), np.percentile(e,99), e.max()))
thr = np.percentile(e, 95)
act = (e > thr).astype(np.int8)
ch = np.where(np.diff(act) != 0)[0]+1
runs = np.diff(np.concatenate(([0], ch, [len(act)])))
P("  bursts above p95: %d runs, top lens %s" % (len(runs), np.sort(runs)[::-1][:12].tolist()))
P("  -> steady HF energy (no bursts) suggests continuous noise injection; bursts suggest data packets")

# ---------- 5) is HF a copy of LF (modulated)? ----------
P("\n=== HF vs LF relation ===")
lf = band_energy(S, 100, 4000); hf = band_energy(S, 8100, 12000)
for lag in (0, 1, 2, 3, 4, 6, 8, 12, 16, 24, 32):
    a = lf[:len(lf)-lag] if lag else lf
    b = hf[lag:]
    c = float(np.dot(a, b)/(np.linalg.norm(a)*np.linalg.norm(b)+1e-12))
    P("  corr(LF, HF shifted %2d) = %+.5f" % (lag, c))
P("  corr(|LF| envelope, |HF| envelope) = %+.5f" % (
    float(np.dot(np.abs(lf), np.abs(hf))/(np.linalg.norm(np.abs(lf))*np.linalg.norm(np.abs(hf))+1e-12))))

open(VS + "/_hfband.txt", "w").write("\n".join(out))
print("done")
