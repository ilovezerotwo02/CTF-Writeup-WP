import sys, os, base64, string
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import mdec3

ROOT = os.path.dirname(os.path.abspath(__file__))
OK = set(string.ascii_letters + string.digits + "_{}-")


def otsu(e):
    hist, edges = np.histogram(e, bins=256)
    c = (edges[:-1] + edges[1:]) / 2.0
    total = hist.sum()
    w0 = np.cumsum(hist).astype(np.float64)
    w1 = total - w0
    m0 = np.cumsum(hist * c)
    m1 = (hist * c).sum() - m0
    v = np.zeros_like(w0)
    m = (w0 > 0) & (w1 > 0)
    v[m] = (m0[m] / w0[m] - m1[m] / w1[m]) ** 2 * w0[m] * w1[m]
    return c[int(np.argmax(v))]


def b32try(s):
    s = s.strip().upper()
    if len(s) < 16 or any(ch not in "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567" for ch in s):
        return None
    pad = "=" * ((8 - len(s) % 8) % 8)
    try:
        raw = base64.b32decode(s + pad, casefold=True)
    except Exception:
        return None
    if all(32 <= b < 127 or b in (9, 10, 13) for b in raw):
        return raw
    return None


sig, sr = mdec3.load(os.path.join(ROOT, "assets", "dy.wav"))
if sig.ndim > 1:
    sig = sig.mean(axis=1)

hits = 0
for f0 in list(range(30, 205, 5)) + [613.7]:
    env, fr, hop = mdec3.band_env(sig, sr, float(f0), bw=6.0 if f0 < 300 else 12.0,
                                 hop_s=0.00399, nfft=8192)
    e = np.asarray(env, dtype=np.float64)
    th = otsu(e)
    R = mdec3.runs(e > th)
    t0 = hop / float(sr)
    for dot in (0.065, 0.070, 0.072, 0.075, 0.080, 0.085, 0.090, 0.100):
        out = mdec3.decode(R, t0, dot)
        s = out[0] if isinstance(out, tuple) else out
        if not s or len(s) < 12:
            continue
        clean = s.replace("/", "").replace(" ", "")
        if all(ch in OK for ch in clean) and b32try(clean):
            print("HIT f0=%s dot=%.3f -> %r" % (f0, dot, s))
            print("    b32 ->", b32try(clean))
            hits += 1
print("total low-band base32 hits:", hits)
