import sys, numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import mdec3 as M

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\sweep2.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n")

def decimate(sig, sr, target=11025):
    # 44.1k -> 11025 = /4，简单 FIR 低通后抽取
    taps = 64
    h = np.hamming(taps + 1)
    h = h / h.sum()
    f = np.convolve(sig, h, mode="same")
    return f[::4], sr // 4

def stft_matrix(sig, nfft, hop):
    win = np.hanning(nfft).astype(np.float32)
    nfr = max(0, (len(sig) - nfft) // hop + 1)
    out = np.empty((nfr, nfft // 2 + 1), dtype=np.float32)
    for i in range(nfr):
        seg = sig[i * hop:i * hop + nfft].astype(np.float32) * win
        out[i] = np.abs(np.fft.rfft(seg))
    return out, hop

def otsu(env):
    hist, edges = np.histogram(env, bins=128)
    c = (edges[:-1] + edges[1:]) / 2
    tot = hist.sum(); s = (hist * c).sum()
    wB = np.cumsum(hist).astype(np.float64); mB = np.cumsum(hist * c)
    wF = tot - wB; mF = s - mB
    with np.errstate(divide="ignore", invalid="ignore"):
        v = (wB * wF) * ((mB / np.maximum(wB, 1e-9) - mF / np.maximum(wF, 1e-9)) ** 2)
    v = np.nan_to_num(v)
    return c[int(np.argmax(v))]

def analyze(env, hop_s, name):
    thr = otsu(env)
    on = env > thr
    R = M.runs(on)
    ons = np.array([l * hop_s for s, l in R if s])
    offs = np.array([l * hop_s for s, l in R if not s])
    if len(ons) < 8:
        return None
    # 量化检验：ON 长度是否聚成两类且比值接近 3
    lo = np.percentile(ons, 15); hi = np.percentile(ons, 85)
    if lo <= 0:
        return None
    ratio = hi / lo
    best = None
    for dot in (lo * 0.9, lo, lo * 1.1):
        txt, ch = M.decode(R, hop_s, dot)
        good = sum(1 for c in txt if c.isalnum() or c == "_")
        bad = txt.count("?")
        if best is None or good - bad > best[0] - best[1]:
            best = (good, bad, dot, txt)
    return dict(name=name, n=len(R), lo=lo, hi=hi, ratio=ratio,
                good=best[0], bad=best[1], dot=best[2], txt=best[3], thr=thr)

def sweep(path, label, fmin=200, fmax=3200, step=10, bw=7.0):
    a, sr = M.load(path)
    mono = a.mean(axis=1) if a.ndim > 1 and a.shape[1] > 1 else a[:, 0]
    P("\n########## %s : n=%d sr=%d dur=%.2fs" % (label, len(mono), sr, len(mono)/sr))
    ds, dsr = decimate(mono, sr)
    nfft, hop = 1024, 44
    P("decimated sr=%d n=%d ; nfft=%d (%.1f ms) hop=%d (%.1f ms)"
      % (dsr, len(ds), nfft, nfft/dsr*1000, hop, hop/dsr*1000))
    S, _ = stft_matrix(ds, nfft, hop)
    fr = np.fft.rfftfreq(nfft, 1.0/dsr)
    hop_s = hop / dsr
    P("stft shape", S.shape, "freq res %.2f Hz" % (fr[1]-fr[0]))

    res = []
    for f0 in range(fmin, fmax + 1, step):
        sel = (fr >= f0 - bw) & (fr <= f0 + bw)
        if sel.sum() == 0: continue
        env = S[:, sel].max(axis=1)
        r = analyze(env, hop_s, "%.1f" % f0)
        if r: res.append(r)
    res.sort(key=lambda r: -(r["good"] - r["bad"]))
    P("\n--- top 20 candidates by (good-bad) ---")
    for r in res[:20]:
        P("f=%-8s runs=%-4d ONlo=%.3fs ONhi=%.3fs ratio=%.2f good=%d bad=%d dot=%.4f :: %s"
          % (r["name"], r["n"], r["lo"], r["hi"], r["ratio"], r["good"], r["bad"], r["dot"], r["txt"][:100]))
    P("\n--- top 10 by structural score (ratio near 3, many runs) ---")
    res2 = [r for r in res if 2.0 < r["ratio"] < 4.5 and r["n"] > 40]
    res2.sort(key=lambda r: -(r["good"] - 2*r["bad"]))
    for r in res2[:10]:
        P("f=%-8s runs=%-4d ratio=%.2f good=%d bad=%d :: %s"
          % (r["name"], r["n"], r["ratio"], r["good"], r["bad"], r["txt"][:100]))
    return res

sweep(r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\dy.wav", "DYSTOPIA")
sweep(r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav", "HAM")
OUT.close()
print("done")
