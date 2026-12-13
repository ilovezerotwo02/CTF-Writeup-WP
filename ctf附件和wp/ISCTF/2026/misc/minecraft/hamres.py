import sys, numpy as np, struct, zlib
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = r"D:\桌面\笔记\src\isctf\misc\minecraft\assets"
SR = 44100

def wav(path):
    d = open(path, "rb").read()
    assert d[:4] == b"RIFF"
    i = 12; ch = 0; sr = 0
    while i < len(d) - 8:
        cid = d[i:i+4]; sz = struct.unpack("<I", d[i+4:i+8])[0]
        if cid == b"fmt ":
            fmt = struct.unpack("<HHIIHH", d[i+8:i+8+16]); ch = fmt[1]; sr = fmt[2]
        elif cid == b"data":
            a = np.frombuffer(d[i+8:i+8+sz], dtype="<i2").astype(np.float64)
            if ch == 2:
                a = a[:len(a)//2*2].reshape(-1, 2).mean(axis=1)
            return a, sr
        i += 8 + sz + (sz & 1)
    raise SystemExit("no data")

x, sr = wav(BASE + r"\ham.wav")
print("ham samples=%d sr=%d dur=%.3fs" % (len(x), sr, len(x)/sr))

F1, F2 = 1549.9102, 1901.5415

# ---- 1) 用 5ms 短窗求两载波瞬时幅度，看是否有快速调制 ----
def amp_short(x, sr, freqs, win_s, hop_s):
    w = int(win_s*sr); h = int(hop_s*sr)
    t = np.arange(w)/sr
    cols = []
    for f in freqs:
        cols += [np.sin(2*np.pi*f*t), np.cos(2*np.pi*f*t)]
    M = np.stack(cols, axis=1)
    out = []
    for s in range(0, len(x)-w, h):
        seg = x[s:s+w]
        c, *_ = np.linalg.lstsq(M, seg, rcond=None)
        out.append([np.hypot(c[0], c[1]), np.hypot(c[2], c[3])])
    return np.array(out), h/sr

A, hop = amp_short(x, sr, (F1, F2), 0.005, 0.005)
print("short-window frames=%d hop=%.4fs" % (len(A), hop))
a1, a2 = A[:, 0], A[:, 1]
r = a1/(a1+a2+1e-12)
print("A1 mean=%.1f A2 mean=%.1f ratio mean=%.4f std=%.4f" % (a1.mean(), a2.mean(), r.mean(), r.std()))
print("ratio histogram (20 bins 0..1):")
hist, edges = np.histogram(r, bins=20, range=(0, 1))
for i, v in enumerate(hist):
    if v: print("   %.2f-%.2f : %d" % (edges[i], edges[i+1], v))

# ---- 2) 残差（减两载波）频谱：找是否有第三层载波 ----
def residual(x, sr, freqs, win_s=0.10):
    w = int(win_s*sr); t = np.arange(w)/sr
    cols = []
    for f in freqs:
        cols += [np.sin(2*np.pi*f*t), np.cos(2*np.pi*f*t)]
    M = np.stack(cols, axis=1)
    res = np.zeros_like(x)
    h = w//2
    for s in range(0, len(x)-w, h):
        seg = x[s:s+w]
        c, *_ = np.linalg.lstsq(M, seg, rcond=None)
        res[s:s+w] += seg - M@c
    return res

res = residual(x, sr, (F1, F2))
print("\nresidual rms=%.2f  signal rms=%.2f  SNR=%.2f dB"
      % (np.sqrt((res**2).mean()), np.sqrt((x**2).mean()),
         10*np.log10((x**2).mean()/((res**2).mean()+1e-12))))

# 残差的全曲平均谱
n = 1 << 15
step = n//2
acc = np.zeros(n//2+1)
cnt = 0
win = np.blackman(n)
for s in range(0, len(res)-n, step):
    acc += np.abs(np.fft.rfft(res[s:s+n]*win))
    cnt += 1
acc /= max(cnt, 1)
freqs = np.fft.rfftfreq(n, 1/sr)
# 打印 1000-4000 Hz 内最高的 25 个峰
mask = (freqs > 800) & (freqs < 6000)
idx = np.argsort(acc[mask])[-25:][::-1]
fw = freqs[mask]
print("\nresidual spectrum top peaks 800-6000 Hz:")
base = acc.max()
for k in idx:
    print("   %8.1f Hz  %.2f dB" % (fw[k], 20*np.log10(acc[mask][k]/base+1e-12)))

# ---- 3) Ogg 页 granule position 序列 ----
def ogg_pages(path):
    d = open(path, "rb").read()
    pages = []
    i = 0
    while i < len(d):
        j = d.find(b"OggS", i)
        if j < 0 or j+27 > len(d): break
        ver = d[j+4]; htype = d[j+5]
        gran = struct.unpack("<q", d[j+6:j+14])[0]
        serial = struct.unpack("<I", d[j+14:j+18])[0]
        nseg = d[j+26]
        seg = d[j+27:j+27+nseg]
        body = sum(seg)
        pages.append((j, htype, gran, serial, nseg, body))
        i = j + 27 + nseg + body
    return pages

for name in ("ham.ogg", "dystopia.ogg"):
    p = ogg_pages(BASE + "\\" + name)
    print("\n%s pages=%d" % (name, len(p)))
    g = [x[2] for x in p]
    print("  granule first=%d last=%d monotonic=%s" % (g[0], g[-1], all(g[i+1] >= g[i] for i in range(len(g)-1))))
    # 找 granule 增量异常（非最后页）
    deltas = [g[i+1]-g[i] for i in range(len(g)-1)]
    if deltas:
        arr = np.array(deltas, dtype=np.int64)
        med = int(np.median(arr))
        odd = [(i, deltas[i]) for i in range(len(deltas)) if abs(deltas[i]-med) > max(4096, med//2)]
        print("  delta median=%d  min=%d max=%d  odd_count=%d" % (med, arr.min(), arr.max(), len(odd)))
        for i, dv in odd[:20]:
            print("     page %d -> %d delta=%d" % (i, i+1, dv))
