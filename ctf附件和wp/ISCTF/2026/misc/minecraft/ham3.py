import sys, os, wave
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\ham3.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

def load(path):
    w = wave.open(path, "rb"); sr = w.getframerate(); ch = w.getnchannels(); n = w.getnframes()
    raw = w.readframes(n); w.close()
    a = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    if ch > 1: a = a.reshape(-1, ch).mean(axis=1)
    return a, sr

sig, sr = load(r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav")
P("ham sr=%d n=%d dur=%.3f" % (sr, len(sig), len(sig)/sr))

# 1) 两音是否同时存在：取 1 秒窗口看频谱
nfft = 16384
seg = sig[int(5.0*sr):int(5.0*sr)+nfft]
sp = np.abs(np.fft.rfft(seg*np.hanning(nfft)))
fr = np.fft.rfftfreq(nfft, 1.0/sr)
for f0 in (1550.0, 1901.5):
    m = (fr > f0-60) & (fr < f0+60)
    P("  window@5s  around %.1f Hz : peak %.1f dB" % (f0, 20*np.log10(sp[m].max()+1e-12)))

# 2) Goertzel 幅度时间序列（每 0.05 s 一帧，两音各自幅度）
def goertzel(x, f, sr):
    n = len(x)
    k = int(0.5 + n*f/sr)
    w = 2*np.pi*k/n
    cw, sw = np.cos(w), np.sin(w)
    coeff = 2*cw
    s0 = s1 = s2 = 0.0
    for v in x:
        s0 = v + coeff*s1 - s2
        s2 = s1; s1 = s0
    return np.sqrt(s1*s1 + s2*s2 - coeff*s1*s2)

hop = int(0.05*sr); win = int(0.10*sr)
F1, F2 = 1549.91, 1901.54
A1, A2, T = [], [], []
i = 0
while i + win <= len(sig):
    x = sig[i:i+win] * np.hanning(win)
    A1.append(goertzel(x, F1, sr)); A2.append(goertzel(x, F2, sr)); T.append(i/sr)
    i += hop
A1 = np.array(A1); A2 = np.array(A2); T = np.array(T)
P("\nframes=%d  A1 mean=%.1f max=%.1f min=%.1f" % (len(A1), A1.mean(), A1.max(), A1.min()))
P("frames=%d  A2 mean=%.1f max=%.1f min=%.1f" % (len(A2), A2.mean(), A2.max(), A2.min()))
tot = A1 + A2
P("A1/(A1+A2) mean=%.4f  std=%.4f  min=%.3f max=%.3f" % (
    (A1/tot).mean(), (A1/tot).std(), (A1/tot).min(), (A1/tot).max()))
P("total power A1+A2  mean=%.1f  std=%.1f  cv=%.4f" % (tot.mean(), tot.std(), tot.std()/tot.mean()))

# 3) 打印每 0.5 s 的幅度，看有没有 on/off 结构
P("\n--- per 0.5 s block: mean A1, mean A2, ratio, total ---")
step = int(0.5/0.05)
for j in range(0, len(A1)-step, step):
    a1 = A1[j:j+step].mean(); a2 = A2[j:j+step].mean()
    P("  t=%7.2f  A1=%9.1f  A2=%9.1f  r=%.4f  tot=%9.1f" % (
        T[j], a1, a2, a1/(a1+a2+1e-9), a1+a2))

OUT.close()
