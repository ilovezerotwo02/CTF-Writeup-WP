import sys, wave, re
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\ham5.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

path = r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav"
w = wave.open(path, "rb"); sr = w.getframerate(); n = w.getnframes()
a = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float64); w.close()
P("sr=%d n=%d dur=%.3f" % (sr, n, n/sr))

F1, F2 = 1549.9102, 1901.5415
hop = int(0.002*sr)     # 2 ms
win = int(0.040*sr)     # 40 ms
ts = np.arange(0, win)
w1 = np.exp(-2j*np.pi*F1*ts/sr); w2 = np.exp(-2j*np.pi*F2*ts/sr)
w1 /= np.linalg.norm(w1); w2 /= np.linalg.norm(w2)

nf = (n - win)//hop
A1 = np.empty(nf); A2 = np.empty(nf)
for i in range(nf):
    seg = a[i*hop:i*hop+win]
    A1[i] = abs(np.dot(seg, w1)); A2[i] = abs(np.dot(seg, w2))
lab = (A2 > A1).astype(np.int8)
P("frames=%d  F2 frac=%.3f" % (nf, lab.mean()))

# segments
segs = []
cur = lab[0]; st = 0
for i in range(1, nf):
    if lab[i] != cur:
        segs.append((cur, st, i)); cur = lab[i]; st = i
segs.append((cur, st, nf))
P("segments=%d" % len(segs))
durs = np.array([(e-s)*hop/sr for _, s, e in segs])
P("dur: min=%.4f max=%.4f mean=%.4f" % (durs.min(), durs.max(), durs.mean()))
# histogram at 5 ms bins
hist = {}
for d in durs:
    b = round(d*200)/200.0
    hist[b] = hist.get(b, 0) + 1
P("\nduration histogram (rounded to 5 ms), sorted by dur (top 40):")
for k in sorted(hist)[:40]:
    P("  %.3f s : %d" % (k, hist[k]))
P("\nduration histogram sorted by count (top 25):")
for k in sorted(hist, key=lambda x: -hist[x])[:25]:
    P("  %.3f s : %d" % (k, hist[k]))

# keep only "real notes" > 0.2 s
real = [(l, s, e, (e-s)*hop/sr) for (l, s, e), d in zip(segs, durs) if (e-s)*hop/sr > 0.2]
P("\nreal notes (>0.2s): %d" % len(real))
rd = np.array([r[3] for r in real])
P("real dur: min=%.4f max=%.4f mean=%.4f std=%.4f" % (rd.min(), rd.max(), rd.mean(), rd.std()))
# 2-means on real durations
lo, hi = rd.min(), rd.max()
for _ in range(60):
    c0, c1 = lo, hi
    m = np.abs(rd-c0) < np.abs(rd-c1)
    lo, hi = rd[m].mean(), rd[~m].mean()
P("kmeans centers: %.4f (n=%d)   %.4f (n=%d)" % (lo, m.sum(), hi, (~m).sum()))
bits = "".join("0" if x else "1" for x in m)
P("bitstring len=%d" % len(bits))
P("bitstring: %s" % bits)
# also try grouped by 8
for name, b in (("short=0", bits), ("short=1", "".join("1" if x else "0" for x in m))):
    if len(b) % 8:
        b = b[:len(b)//8*8]
    bs = bytes(int(b[i:i+8], 2) for i in range(0, len(b), 8))
    P("  [%s] %d bytes: %r" % (name, len(bs), bs[:80]))
    P("  [%s] printable: %r" % (name, re.findall(rb"[\x20-\x7e]{4,}", bs)[:20]))
OUT.close()
