import sys, numpy as np
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import mdec3 as M
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\lr2.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n")

WAV = r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\dy.wav"
a, sr = M.load(WAV)
P("shape", a.shape, "sr", sr)

def go(name, sig, f0=613.7, th=287.0, bw=12.0):
    env, fs, hop = M.band_env(sig, sr, f0, bw)
    hop_s = hop / sr
    on = env > th
    R = M.runs(on)
    ons = sorted(round(l * hop_s * 1000, 1) for s, l in R if s)
    offs = sorted(round(l * hop_s * 1000, 1) for s, l in R if not s)
    P("\n===== %s  runs=%d  hop_s=%.5f" % (name, len(R), hop_s))
    P("  ON  ms (uniq):", sorted(set(ons))[:25])
    P("  OFF ms (uniq):", sorted(set(offs))[:25])
    best = None
    for dot in (0.0795, 0.08, 0.082, 0.09):
        txt, ch = M.decode(R, hop_s, dot)
        good = sum(1 for c in txt if c.isalnum() or c == '_')
        P("  dot=%.4f good=%2d bad=%2d :: %s" % (dot, good, txt.count('?'), txt[:120]))
        if best is None or good > best[0]:
            best = (good, dot, txt, ch)
    P("  BEST dot=%.4f -> %s" % (best[1], best[2]))
    return best

for nm, sig in (("LEFT", a[:, 0]), ("RIGHT", a[:, 1]),
                ("MID", a.mean(axis=1)),
                ("SIDE", (a[:, 0] - a[:, 1]) / 2)):
    go(nm, sig)
OUT.close()
print("done")
