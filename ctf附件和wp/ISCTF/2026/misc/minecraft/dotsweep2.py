import sys, numpy as np, base64
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import mdec3
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\dotsweep2.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

def otsu(x):
    h, edges = np.histogram(x, bins=256)
    p = h.astype(np.float64); p /= (p.sum() or 1)
    om = np.cumsum(p); mu = np.cumsum(p * (edges[:-1]+edges[1:])/2); mu_t = mu[-1]
    with np.errstate(divide="ignore", invalid="ignore"):
        sb = (mu_t*om - mu)**2 / (om*(1-om))
    sb = np.nan_to_num(sb)
    k = int(np.argmax(sb))
    return float((edges[k]+edges[k+1])/2)

a, sr = mdec3.load(r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\dy.wav")
sig = a.mean(axis=1)
env, fs, hop = mdec3.band_env(sig, sr, 613.7, 12.0, 0.00399, 8192)
hop_s = hop / sr
th = otsu(env)
P("frames=%d hop_s=%.5f otsu_th=%.4f env min=%.4f max=%.4f" % (len(env), hop_s, th, env.min(), env.max()))
on = env > th
R = mdec3.runs(on)
P("runs=%d  ON=%d OFF=%d" % (len(R), sum(1 for s,_ in R if s), sum(1 for s,_ in R if not s)))

# 穷举 dot：对每个 dot 解码，收集所有不含 ? 的串，并试 base32
seen = {}
for dot in np.arange(0.050, 0.150, 0.0005):
    txt, ch = mdec3.decode(R, hop_s, float(dot))
    core = txt.replace(" ", "")
    if not core or "?" in core or "#" in core:
        continue
    if core in seen:
        continue
    seen[core] = (round(float(dot), 4), txt)
    ok = None
    for pad in ("", "=", "==", "===", "====", "=====", "======", "======="):
        try:
            ok = base64.b32decode(core + pad); break
        except Exception:
            pass
    if ok and all(32 <= c < 127 for c in ok):
        P("  !! dot=%.4f len=%d  %r  -> b32 %r" % (dot, len(core), core, ok))

P("\n=== all distinct clean decodings ===")
for core, (dot, txt) in sorted(seen.items(), key=lambda kv: kv[1][0]):
    P("  dot=%.4f len=%2d %r" % (dot, len(core), core))
P("  total distinct: %d" % len(seen))
OUT.close()
