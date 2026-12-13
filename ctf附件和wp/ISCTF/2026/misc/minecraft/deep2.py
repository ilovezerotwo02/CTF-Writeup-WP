import sys, wave, struct, math, json
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\deep2.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a)
    print(s); OUT.write(s + "\n")

def load_wav(p):
    w = wave.open(p, "rb")
    sr = w.getframerate(); n = w.getnframes(); ch = w.getnchannels()
    d = w.readframes(n)
    a = np.frombuffer(d, dtype="<i2").astype(np.float64)
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    return a, sr

# ============ 1. ham 双音：每个 run 的真实主频 ============
P("="*70)
P("1. ham: per-run dominant frequency")
ham, sr = load_wav(r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav")
P("ham len", len(ham), "sr", sr, "dur", len(ham)/sr)

hop = 441          # 10 ms
nfft = 4096
win = np.hanning(nfft)
frames = []
for i in range(0, len(ham)-nfft, hop):
    frames.append(np.abs(np.fft.rfft(ham[i:i+nfft]*win)))
S = np.array(frames)
freqs = np.fft.rfftfreq(nfft, 1.0/sr)
band = (freqs >= 1000) & (freqs <= 2600)
Sb = S[:, band]
fb = freqs[band]
peak_idx = Sb.argmax(axis=1)
peak_f = fb[peak_idx]
peak_e = Sb[np.arange(len(Sb)), peak_idx]

# 主频直方图（能量加权聚类）
P("peak freq min/max", round(peak_f.min(),1), round(peak_f.max(),1))
h, edges = np.histogram(peak_f, bins=80, range=(1000, 2600))
for i in range(80):
    if h[i] > 50:
        P("  freq %7.1f - %7.1f Hz : %d frames" % (edges[i], edges[i+1], h[i]))

# 用中位能量做阈值找 run
thr = np.median(peak_e) * 0.5
on = peak_e > thr
runs = []
i = 0
while i < len(on):
    j = i
    while j < len(on) and on[j] == on[i]:
        j += 1
    runs.append((on[i], i, j, j-i))
    i = j
P("total runs", len(runs))
P("run length hist:")
lh = {}
for v, a, b, L in runs:
    lh[L] = lh.get(L, 0) + 1
for L in sorted(lh):
    P("   len %4d frames (%.2f s) : %d" % (L, L*hop/sr, lh[L]))

# 每个 0.49s 段内的主频（取 run 中点）
P("")
P("per-run peak freq (first 60 runs, len>30):")
cnt = 0
for v, a, b, L in runs:
    if L < 30:
        continue
    mid = (a+b)//2
    P("   t=%7.3f s  len=%4d  peak=%7.1f Hz  E=%9.1f" % (mid*hop/sr, L, peak_f[mid], peak_e[mid]))
    cnt += 1
    if cnt >= 60:
        break

# 主频值聚类（四舍五入到 10 Hz）
P("")
cl = {}
for v, a, b, L in runs:
    if L < 30:
        continue
    mid = (a+b)//2
    k = int(round(peak_f[mid]/10.0)*10)
    cl[k] = cl.get(k, 0) + 1
P("peak-freq clusters (10 Hz bins) over runs len>30:")
for k in sorted(cl):
    P("   %5d Hz : %d runs" % (k, cl[k]))

# ============ 2. dystopia 150.5s 之后的结构 ============
P("")
P("="*70)
P("2. dystopia: runs after 150.5 s")
dy, sr2 = load_wav(r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\dy.wav")
P("dy len", len(dy), "sr", sr2, "dur", len(dy)/sr2)

def band_env(sig, sr, f0, bw=12.0, hop_s=0.004, nfft=8192):
    hop = int(round(hop_s*sr))
    win = np.hanning(nfft)
    fr = np.fft.rfftfreq(nfft, 1.0/sr)
    sel = (fr >= f0-bw) & (fr <= f0+bw)
    out = []
    for i in range(0, len(sig)-nfft, hop):
        sp = np.abs(np.fft.rfft(sig[i:i+nfft]*win))
        out.append(sp[sel].sum())
    return np.array(out), hop

env, hh = band_env(dy, sr2, 613.7, bw=12.0)
P("env frames", len(env), "hop s", hh/sr2)
# Otsu
h_e, edges_e = np.histogram(env, bins=256)
p = h_e / h_e.sum()
omega = np.cumsum(p); mu = np.cumsum(p * edges_e[:-1])
mu_t = mu[-1]
sigma = (mu_t*omega - mu)**2 / (omega*(1-omega) + 1e-12)
th = edges_e[np.argmax(sigma)]
P("otsu threshold", th)
on2 = env > th
runs2 = []
i = 0
while i < len(on2):
    j = i
    while j < len(on2) and on2[j] == on2[i]:
        j += 1
    runs2.append((bool(on2[i]), i, j, j-i))
    i = j
P("total runs", len(runs2))
for v, a, b, L in runs2:
    t0 = a*hh/sr2; t1 = b*hh/sr2
    if t0 < 148.0:
        continue
    P("   %s  t=%8.3f - %8.3f  len=%4d (%.1f ms)" % ("ON " if v else "off", t0, t1, L, L*hh/sr2*1000))

# ============ 3. ham LSB stego 检查 ============
P("")
P("="*70)
P("3. ham.wav LSB check")
w = wave.open(r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav", "rb")
raw = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
lsb = (raw & 1).astype(np.uint8)
P("lsb len", len(lsb), "ones ratio", round(lsb.mean(), 4))
# 取前 64 字节的 8bit LSB
bits = lsb[:8*64]
by = np.packbits(bits)
P("first 64 LSB bytes:", repr(bytes(by)))
OUT.close()
print("done")
