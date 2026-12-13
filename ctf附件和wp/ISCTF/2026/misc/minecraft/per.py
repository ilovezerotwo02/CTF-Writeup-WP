import sys, numpy as np, wave
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
P = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav'
w = wave.open(P, 'rb'); sr = w.getframerate(); n = w.getnframes()
a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64); w.close()
N = len(a)

# --- 1ms 瞬时频率（复下变频，稳）---
t = np.arange(N) / sr
z = a * np.exp(-2j * np.pi * 1800.0 * t)
# boxcar 抗混叠
k = 10
cz = np.cumsum(np.concatenate([[0], z]))
cs = np.concatenate([[0], np.conj(z)])
# 简单平均抽取
zz = z[: (N // k) * k].reshape(-1, k).mean(axis=1)
sr2 = sr / k
ph = np.unwrap(np.angle(zz))
fi = np.gradient(ph) * sr2 / (2 * np.pi) + 1800.0
print('fi: n=%d sr2=%.0f min %.1f max %.1f mean %.1f' % (len(fi), sr2, fi.min(), fi.max(), fi.mean()))

LOW, HIGH = 1500.0, 2350.0
g = np.clip((fi - LOW) / (HIGH - LOW), 0, 1)

M = 1000  # ms per sample grid already 1ms: sr2==4410? no. resample to 1ms
# 重采样到 1 ms
idx = np.arange(0, len(g) * 1000.0 / sr2).astype(int)
gi = np.interp(np.arange(len(idx)) * (sr2 / 1000.0), np.arange(len(g)), g)
print('gi len', len(gi), 'dur ms', len(gi))

def build(period, nrows):
    img = np.zeros((nrows, period), dtype=np.float32)
    for r in range(nrows):
        s0 = r * period
        seg = gi[s0:s0 + period]
        img[r, :len(seg)] = seg
    return img

for per in (1002, 734, 741, 750):
    nrows = len(gi) // per
    img = build(per, nrows)
    im = Image.fromarray((np.clip(1 - img[:, :min(per, 1024)], 0, 1) * 255).astype(np.uint8))
    sc = max(1, 1600 // min(per, 1024))
    im = im.resize((im.width * sc, im.height * min(sc, 3)), Image.NEAREST)
    out = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\per%d.png' % per
    im.save(out)
    print(out, im.size, 'nrows', nrows)
