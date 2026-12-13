import sys, numpy as np, struct
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
BASE = r"D:\桌面\笔记\src\isctf\misc\minecraft\assets"

def wav(path):
    d = open(path, "rb").read()
    i = 12; ch = 0; sr = 0
    while i < len(d) - 8:
        cid = d[i:i+4]; sz = struct.unpack("<I", d[i+4:i+8])[0]
        if cid == b"fmt ":
            f = struct.unpack("<HHIIHH", d[i+8:i+24]); ch = f[1]; sr = f[2]
        elif cid == b"data":
            a = np.frombuffer(d[i+8:i+8+sz], dtype="<i2").astype(np.float64)
            if ch == 2: a = a[:len(a)//2*2].reshape(-1,2).mean(axis=1)
            return a, sr
        i += 8 + sz + (sz & 1)
    raise SystemExit("nodata")

x, sr = wav(BASE + r"\ham.wav")
print("n=%d dur=%.3f" % (len(x), len(x)/sr))

# ---- A. 用窄带滤波 + Hilbert 求两个载波的瞬时频率，逐 20ms ----
def bandpass_hilbert(x, sr, f0, bw):
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1/sr)
    X[(f < f0-bw/2) | (f > f0+bw/2)] = 0
    z = np.fft.irfft(X, n)
    # 解析信号
    Z = np.fft.fft(z)
    h = np.zeros(len(Z)); h[0] = 1
    if len(Z) % 2 == 0:
        h[1:len(Z)//2] = 2; h[len(Z)//2] = 1
    else:
        h[1:(len(Z)+1)//2] = 2
    a = np.fft.ifft(Z*h)
    return a

for name, f0 in (("F1", 1549.91), ("F2", 1901.54)):
    a = bandpass_hilbert(x, sr, f0, 60.0)
    env = np.abs(a)
    ph = np.unwrap(np.angle(a))
    inst = np.diff(ph) * sr / (2*np.pi)
    # 只在 env 高的地方统计
    thr = np.percentile(env, 70)
    m = env[:-1] > thr
    v = inst[m]
    print("\n%s: env p70=%.1f  inst_freq mean=%.4f median=%.4f std=%.4f" %
          (name, thr, v.mean(), np.median(v), v.std()))
    # 逐 1s 求中位频率，看漂移
    print("  per-second median freq (first 30 s):")
    out = []
    for s in range(0, 30):
        lo, hi = s*sr, (s+1)*sr
        seg = inst[lo:hi][env[lo:hi] > thr]
        if len(seg) > 100:
            out.append("%.3f" % np.median(seg))
    print("   ", " ".join(out))

# ---- B. 相位差（两载波之间）
a1 = bandpass_hilbert(x, sr, 1549.91, 60.0)
a2 = bandpass_hilbert(x, sr, 1901.54, 60.0)
def phase_at(a, sr, t0, w=0.002):
    i = int(t0*sr); n = int(w*sr)
    seg = a[i:i+n]
    if len(seg) < n: return None
    # 对 seg 做单频最小二乘
    return float(np.angle(np.sum(seg)))
print("\n=== 相位（每 0.5 s 采样）===")
for s in range(0, 12):
    t = s*0.5 + 0.1
    p1 = phase_at(a1, sr, t); p2 = phase_at(a2, sr, t)
    if p1 is not None:
        print("  t=%5.2f  argA1=%+.4f  argA2=%+.4f  diff=%+.4f" % (t, p1, p2, p2-p1))
