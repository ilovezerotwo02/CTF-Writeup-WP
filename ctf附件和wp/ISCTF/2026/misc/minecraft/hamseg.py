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
            if ch == 2:
                a = a[:len(a)//2*2].reshape(-1, 2).mean(axis=1)
            return a, sr
        i += 8 + sz + (sz & 1)
    raise SystemExit("nodata")

x, sr = wav(BASE + r"\ham.wav")
F1, F2 = 1549.9102, 1901.5415
print("ham n=%d dur=%.3fs" % (len(x), len(x)/sr))

# ---- 高分辨率分段：1ms hop / 8ms 窗 ----
win = int(0.008*sr); hop = int(0.001*sr)
t = np.arange(win)/sr
M = np.stack([np.sin(2*np.pi*F1*t), np.cos(2*np.pi*F1*t),
              np.sin(2*np.pi*F2*t), np.cos(2*np.pi*F2*t)], axis=1)
nfr = (len(x)-win)//hop
a1 = np.empty(nfr); a2 = np.empty(nfr)
for k in range(nfr):
    s = k*hop
    c, *_ = np.linalg.lstsq(M, x[s:s+win], rcond=None)
    a1[k] = np.hypot(c[0], c[1]); a2[k] = np.hypot(c[2], c[3])
which = (a2 > a1).astype(np.int8)          # 1 = F2, 0 = F1
conf = np.abs(a2-a1)/(a1+a2+1e-9)

# 分段
segs = []
i = 0
while i < nfr:
    j = i
    while j+1 < nfr and which[j+1] == which[i]:
        j += 1
    segs.append((i*hop/sr, (j-i+1)*hop/sr, int(which[i]),
                 float(conf[i:j+1].mean())))
    i = j+1

print("segments=%d" % len(segs))
durs = np.array([s[1] for s in segs])
print("dur: min=%.4f max=%.4f mean=%.4f median=%.4f" %
      (durs.min(), durs.max(), durs.mean(), np.median(durs)))

# 直方图
print("\nduration histogram (0.02s bins, up to 1.2s):")
h, e = np.histogram(durs, bins=60, range=(0, 1.2))
for k in range(60):
    if h[k]: print("   %.2f-%.2f : %d" % (e[k], e[k+1], h[k]))

# 长段 (>0.30s) 全打印，标出异常
long_segs = [s for s in segs if s[1] > 0.30]
print("\nlong segments (>0.30s): %d" % len(long_segs))
arr = np.array([s[1] for s in long_segs])
med = np.median(arr)
print("median long dur = %.4f" % med)
print("\nall long segments where |dur-med| > 0.008 :")
odd = [s for s in long_segs if abs(s[1]-med) > 0.008]
print("odd count = %d / %d" % (len(odd), len(long_segs)))
for k, s in enumerate(odd[:120]):
    print("   #%3d  t=%8.3f  dur=%.4f  %s  conf=%.3f" %
          (k, s[0], s[1], "F2" if s[2] else "F1", s[3]))

# 短段全打印
short = [s for s in segs if s[1] <= 0.30]
print("\nshort segments (<=0.30s): %d" % len(short))
for k, s in enumerate(short[:80]):
    print("   #%3d  t=%8.3f  dur=%.4f  %s  conf=%.3f" %
          (k, s[0], s[1], "F2" if s[2] else "F1", s[3]))

# 交替检查
brk = [k for k in range(1, len(segs)) if segs[k][2] == segs[k-1][2] and segs[k][1] > 0.10]
print("\nsame-tone consecutive (both >0.10s) = %d" % len(brk))
for k in brk[:40]:
    print("   at t=%.3f  dur %.4f + %.4f  tone=%s" %
          (segs[k-1][0], segs[k-1][1], segs[k][1], "F2" if segs[k][2] else "F1"))
