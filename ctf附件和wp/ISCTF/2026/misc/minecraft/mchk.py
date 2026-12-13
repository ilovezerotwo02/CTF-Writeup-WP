import sys, os, base64
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import mdec3

ROOT = os.path.dirname(os.path.abspath(__file__))
sig, sr = mdec3.load(os.path.join(ROOT, "assets", "dy.wav"))
if sig.ndim > 1:
    sig = sig.mean(axis=1)

env, fr, hop = mdec3.band_env(sig, sr, 613.7, bw=12.0, hop_s=0.00399, nfft=8192)
e = np.asarray(env, dtype=np.float64)

# Otsu like mdec3 main
hist, edges = np.histogram(e, bins=256)
centers = (edges[:-1] + edges[1:]) / 2.0
total = hist.sum()
w0 = np.cumsum(hist).astype(np.float64)
w1 = total - w0
m0 = np.cumsum(hist * centers)
m1 = (hist * centers).sum() - m0
var = np.zeros_like(w0)
mask = (w0 > 0) & (w1 > 0)
var[mask] = (m0[mask] / w0[mask] - m1[mask] / w1[mask]) ** 2 * w0[mask] * w1[mask]
th = centers[int(np.argmax(var))]
print("otsu th=%.4f" % th)

on = e > th
R = mdec3.runs(on)
print("runs", len(R), "on", sum(1 for b, l in R if b))

s = mdec3.decode(R, hop, 0.072, dash_ratio=2.4, tol=0.55)
print("decoded repr:", repr(s))
core = "".join(c for c in s if c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567")
print("core len", len(core), core)
try:
    print("b32:", base64.b32decode(core, casefold=True))
except Exception as ex:
    print("b32 fail", ex)
