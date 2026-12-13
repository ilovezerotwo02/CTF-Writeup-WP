import sys, os, base64
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import mdec3

ROOT = os.path.dirname(os.path.abspath(__file__))
B32 = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ234567")


def otsu(e):
    hist, edges = np.histogram(e, bins=256)
    c = (edges[:-1] + edges[1:]) / 2.0
    total = hist.sum()
    w0 = np.cumsum(hist).astype(np.float64)
    w1 = total - w0
    m0 = np.cumsum(hist * c)
    m1 = (hist * c).sum() - m0
    var = np.zeros_like(w0)
    m = (w0 > 0) & (w1 > 0)
    var[m] = (m0[m] / w0[m] - m1[m] / w1[m]) ** 2 * w0[m] * w1[m]
    return c[int(np.argmax(var))]


sig, sr = mdec3.load(os.path.join(ROOT, "assets", "dy.wav"))
if sig.ndim > 1:
    sig = sig.mean(axis=1)

results = {}
tried = 0
for bw in (8.0, 10.0, 12.0, 15.0, 18.0, 25.0):
    env, fr, hop = mdec3.band_env(sig, sr, 613.7, bw=bw, hop_s=0.00399, nfft=8192)
    hop_s = hop / sr                      # <-- seconds, as mdec3 main does
    e = np.asarray(env, dtype=np.float64)
    th = otsu(e)
    R = mdec3.runs(e > th)
    print("bw=%.1f hop_s=%.6f th=%.2f runs=%d on=%d" % (bw, hop_s, th, len(R), sum(1 for b, l in R if b)))
    for dot in (0.065, 0.070, 0.072, 0.074, 0.078, 0.082, 0.086, 0.090, 0.100):
        for dr in (2.0, 2.2, 2.4, 2.6, 2.8):
            for tol in (0.35, 0.45, 0.55, 0.65):
                tried += 1
                out = mdec3.decode(R, hop_s, dot, dash_ratio=dr, tol=tol)
                s = out[0] if isinstance(out, tuple) else out
                core = "".join(ch for ch in s if ch in B32)
                if len(core) < 32 or len(core) % 8 != 0:
                    continue
                try:
                    raw = base64.b32decode(core, casefold=True)
                except Exception:
                    continue
                if all(32 <= b < 127 for b in raw):
                    results.setdefault(raw.decode("ascii"), []).append((bw, dot, dr, tol, len(core)))

print("\ntried=%d" % tried)
print("=== distinct printable base32 payloads: %d ===" % len(results))
for k in sorted(results, key=lambda k: -len(results[k])):
    print("%-44s n=%-4d e.g. bw=%.1f dot=%.3f dr=%.1f tol=%.2f len=%d" % ((repr(k), len(results[k])) + results[k][0]))
