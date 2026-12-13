import sys, numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import mdec3

sig, sr = mdec3.load(r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav")
if sig.ndim > 1:
    sig = sig.mean(axis=1)
print("sr", sr, "n", len(sig), "dur", len(sig)/sr)

F1, F2 = 1549.9102, 1901.5415

def amp_at(x, sr, f):
    t = np.arange(len(x)) / sr
    c = np.cos(2*np.pi*f*t); s = np.sin(2*np.pi*f*t)
    A = np.stack([c, s], axis=1)
    coef, *_ = np.linalg.lstsq(A, x, rcond=None)
    return float(np.hypot(*coef))

# 1 ms hop / 8 ms window -> precise boundary
hop = int(0.001*sr); win = int(0.008*sr)
n = (len(sig)-win)//hop
a1 = np.empty(n); a2 = np.empty(n)
for i in range(n):
    x = sig[i*hop:i*hop+win]
    a1[i] = amp_at(x, sr, F1)
    a2[i] = amp_at(x, sr, F2)

dom = np.where(a1 > a2, 1, 2)
conf = np.abs(a1-a2)/(a1+a2+1e-9)
# clean dominant only
on = conf > 0.55
print("frames", n, "confident", int(on.sum()), "frac", on.mean())

# runs of dominant carrier (with hysteresis: require 3 consecutive)
segs = []
i = 0
while i < n:
    if not on[i]:
        i += 1; continue
    j = i
    while j+1 < n and on[j+1] and dom[j+1] == dom[i]:
        j += 1
    if j-i >= 20:            # >= 20 ms
        segs.append((i*hop/sr, (j-i+1)*hop/sr, int(dom[i])))
    i = j+1

print("segments", len(segs))
durs = np.array([d for _, d, _ in segs])
print("dur min %.4f max %.4f mean %.4f median %.4f" % (durs.min(), durs.max(), durs.mean(), np.median(durs)))

long_ = durs[durs > 0.35]
print("\nlong segments (>.35s):", len(long_))
print("sorted unique (rounded to 1ms):")
u, c = np.unique(np.round(long_, 3), return_counts=True)
for x, k in zip(u, c):
    if k >= 3:
        print("   %.3f  x%d" % (x, k))

# histogram
h, edges = np.histogram(long_, bins=24)
print("\nhistogram:")
for k, (lo, hi) in enumerate(zip(edges[:-1], edges[1:])):
    if h[k]:
        print("   %.4f-%.4f : %s %d" % (lo, hi, "#"*min(60, h[k]), h[k]))

# binary decode attempt: split at global median
print("\n== binary decode from long segment lengths ==")
med = np.median(long_)
bits = (long_ > med).astype(int)
print("median %.4f  ones %d zeros %d" % (med, bits.sum(), len(bits)-bits.sum()))
print("bit string:", "".join(map(str, bits))[:200])

def try_all(bitseq, label):
    for off in range(8):
        bs = bitseq[off:]
        for nb in (8,):
            nby = len(bs)//nb
            raw = bytearray()
            for k in range(nby):
                v = 0
                for b in bs[k*nb:(k+1)*nb]:
                    v = (v << 1) | int(b)
                raw.append(v)
            txt = bytes(raw)
            printable = sum(1 for x in txt if 32 <= x < 127 or x in (10, 13, 9))
            if nby and printable/nby > 0.85:
                print("   [%s off=%d] %r" % (label, off, txt[:80]))
        # also LSB-first packing
        raw = bytearray(); nby = len(bs)//8
        for k in range(nby):
            v = 0
            for j, b in enumerate(bs[k*8:(k+1)*8]):
                v |= int(b) << j
            raw.append(v)
        txt = bytes(raw)
        printable = sum(1 for x in txt if 32 <= x < 127)
        if nby and printable/nby > 0.85:
            print("   [%s off=%d LSBfirst] %r" % (label, off, txt[:80]))

try_all(bits, "len>median")
try_all(1-bits, "len<=median")

# pitch sequence as bits (F1=0 F2=1)
pitch = np.array([p-1 for _, _, p in segs if _ > 0.35])
print("\npitch bits len", len(pitch), "ones", pitch.sum())
print("pitch:", "".join(map(str, pitch))[:200])
try_all(pitch, "pitch")
