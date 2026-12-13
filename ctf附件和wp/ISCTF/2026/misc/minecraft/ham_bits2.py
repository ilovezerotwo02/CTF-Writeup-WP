import sys, os, math, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import numpy as np, wave

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\ham_bits2.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

A = r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav"
w = wave.open(A, "rb")
n = w.getnframes(); sr = w.getframerate()
sig = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float64)

F1, F2 = 1549.9102, 1901.5415
hop = int(0.005 * sr); win = int(0.040 * sr)
frames = (len(sig) - win) // hop
idx = np.arange(win)
ph1 = np.exp(-1j * 2 * math.pi * F1 * idx / sr)
ph2 = np.exp(-1j * 2 * math.pi * F2 * idx / sr)

e1 = np.zeros(frames); e2 = np.zeros(frames)
for i in range(frames):
    seg = sig[i*hop:i*hop+win]
    e1[i] = abs(np.dot(seg, ph1)); e2[i] = abs(np.dot(seg, ph2))
which = (e2 > e1).astype(np.int8)

bounds = [0]
for i in range(1, frames):
    if which[i] != which[i-1]: bounds.append(i)
bounds.append(frames)
segs = [(a, b, int(which[a])) for a, b in zip(bounds[:-1], bounds[1:])]
P(f"segments={len(segs)}")

# 严格交替检查
breaks = []
for i in range(1, len(segs)):
    if segs[i][2] == segs[i-1][2]:
        breaks.append(i)
P(f"alternation breaks (same tone twice in a row): {len(breaks)}")
P("break indices: " + str(breaks[:60]))

# 只保留「长段」（>0.15s，即真正的音符）来看宏观结构
long_segs = [(a, b, t) for a, b, t in segs if (b-a)*hop/sr > 0.15]
P(f"\nlong segments (>{0.15}s): {len(long_segs)}")
bits = "".join(str(t) for a, b, t in long_segs)
P(f"long bits len={len(bits)}")
P("long bits: " + bits)

# 宏观：把全曲按时长分成若干块，看每块的主导音
P("\ntimeline of long segments (start_s, dur, tone):")
for a, b, t in long_segs:
    P(f"  {a*hop/sr:8.2f}  {(b-a)*hop/sr:6.3f}  {'F2-1901' if t else 'F1-1550'}")

# 检查是否有 0 值/静音段
P("\n--- check for silence / third frequency ---")
# 每帧总能量
energy = np.zeros(frames)
for i in range(frames):
    seg = sig[i*hop:i*hop+win]
    energy[i] = np.sqrt((seg**2).mean())
P(f"frame rms: min={energy.min():.1f} p1={np.percentile(energy,1):.1f} median={np.median(energy):.1f} max={energy.max():.1f}")
low = np.where(energy < np.median(energy) * 0.2)[0]
P(f"frames with rms < 20% median: {len(low)}  at {[round(x*hop/sr,2) for x in low[:40]]}")

OUT.close()
