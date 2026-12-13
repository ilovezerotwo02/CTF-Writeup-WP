import sys, os, itertools, base64
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import mdec3

ROOT = os.path.dirname(os.path.abspath(__file__))
WAV = os.path.join(ROOT, "assets", "dy.wav")

sig, sr = mdec3.load(WAV)
if sig.ndim > 1:
    sig = sig.mean(axis=1)

print("loaded", sig.shape, sr)

results = {}
seen_specs = []

for bw in (8.0, 12.0, 18.0, 25.0):
    env, fr, hop = mdec3.band_env(sig, sr, 613.7, bw=bw, hop_s=0.00399, nfft=8192)
    e = np.asarray(env, dtype=np.float64)
    lo, hi = np.percentile(e, 10), np.percentile(e, 90)
    th = (lo + hi) / 2.0
    on = e > th
    R = mdec3.runs(on)
    print("bw=%.1f frames=%d th=%.1f runs=%d" % (bw, len(e), th, len(R)))

    for dot in (0.0700, 0.0710, 0.0720, 0.0730, 0.0740):
        for dr in (2.0, 2.2, 2.4, 2.6, 2.8):
            for tol in (0.35, 0.45, 0.55, 0.65):
                try:
                    s = mdec3.decode(R, hop, dot, dash_ratio=dr, tol=tol)
                except Exception:
                    continue
                if not isinstance(s, str):
                    continue
                core = "".join(c for c in s if c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567")
                if len(core) < 32 or len(core) % 8 != 0:
                    continue
                try:
                    raw = base64.b32decode(core, casefold=True)
                except Exception:
                    continue
                if all(32 <= b < 127 for b in raw):
                    key = raw.decode("ascii")
                    spec = (bw, dot, dr, tol, len(core))
                    results.setdefault(key, []).append(spec)

print()
print("=== distinct printable base32 payloads: %d ===" % len(results))
for k in sorted(results, key=lambda k: -len(results[k])):
    print("%-40s  n=%-4d e.g. %s" % (repr(k), len(results[k]), results[k][0]))
