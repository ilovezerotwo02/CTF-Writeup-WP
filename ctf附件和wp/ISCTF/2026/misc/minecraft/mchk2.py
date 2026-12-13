import sys, os, base64
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import mdec3

ROOT = os.path.dirname(os.path.abspath(__file__))
B32 = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ234567")

sig, sr = mdec3.load(os.path.join(ROOT, "assets", "dy.wav"))
if sig.ndim > 1:
    sig = sig.mean(axis=1)

env, fr, hop = mdec3.band_env(sig, sr, 613.7, bw=12.0, hop_s=0.00399, nfft=8192)
e = np.asarray(env, dtype=np.float64)
th = 428.4857
R = mdec3.runs(e > th)
for dot in (0.070, 0.071, 0.072, 0.0725, 0.073, 0.074, 0.08, 0.09):
    out = mdec3.decode(R, hop, dot, dash_ratio=2.4, tol=0.55)
    s = out[0] if isinstance(out, tuple) else out
    core = "".join(ch for ch in s if ch in B32)
    print("dot=%.4f  s=%r" % (dot, s))
    print("            core len=%d %r" % (len(core), core))
