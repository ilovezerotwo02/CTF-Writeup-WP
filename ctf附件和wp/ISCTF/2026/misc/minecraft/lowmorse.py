import sys, os, base64
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import mdec3

ROOT = os.path.dirname(os.path.abspath(__file__))
B32 = "KBQXE5BAGI5CA33OGVPU63S7IMYG24DMMV2GS3TH"

raw = base64.b32decode(B32, casefold=True)
print("bytes:", raw)
print("len:", len(raw))
for i, b in enumerate(raw):
    print("  [%2d] 0x%02x %r %s" % (i, b, chr(b), "upper" if 65 <= b <= 90 else ("lower" if 97 <= b <= 122 else "other")))
print("re-encode match:", base64.b32encode(raw).decode() == B32)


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


sig, sr = mdec3.load(os.path.join(ROOT, "assets", "dy.wav"))
if sig.ndim > 1:
    sig = sig.mean(axis=1)

print("\n=== low frequency morse scan 30-200 Hz on dystopia ===")
best = []
for f0 in range(30, 201, 5):
    env, fr, hop = mdec3.band_env(sig, sr, float(f0), bw=6.0, hop_s=0.00399, nfft=8192)
    e = np.asarray(env, dtype=np.float64)
    th = otsu(e)
    on = e > th
    R = mdec3.runs(on)
    ons = [l for s, l in R if s]
    if len(ons) < 20:
        continue
    a = np.array(sorted(ons), dtype=np.float64)
    d90 = np.percentile(a, 90)
    d10 = np.percentile(a, 10)
    ratio = d90 / max(d10, 1e-9)
    cont = (np.percentile(e, 95) + 1e-9) / (np.percentile(e, 40) + 1e-9)
    best.append((ratio, f0, len(R), round(th, 3), round(cont, 2)))

best.sort(reverse=True)
for r, f0, nr, th, cont in best[:10]:
    print("  f0=%3d ratio=%.2f runs=%d th=%.3f contrast=%.2f" % (f0, r, nr, th, cont))
