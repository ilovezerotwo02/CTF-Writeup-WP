import sys, wave
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\deep3.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s+"\n")

def load_wav(p):
    w = wave.open(p, "rb"); sr=w.getframerate(); n=w.getnframes(); ch=w.getnchannels()
    a = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float64)
    if ch>1: a = a.reshape(-1,ch).mean(axis=1)
    return a, sr

ham, sr = load_wav(r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav")
P("ham", len(ham), sr)

# --- 窄带通 1880-1935 Hz，用 FFT 掩码 ---
n = len(ham)
S = np.fft.rfft(ham)
f = np.fft.rfftfreq(n, 1.0/sr)
mask = (f>=1880)&(f<=1935)
S2 = np.zeros_like(S); S2[mask] = S[mask]
tone = np.fft.irfft(S2, n)

# --- 瞬时频率（Hilbert 近似：解析信号 = irfft 单边谱 *2）---
S3 = np.zeros_like(S); S3[mask] = S[mask]*2
ana = np.fft.irfft(S3, n) + 1j*np.fft.irfft(1j*S3, n)
# 更稳妥：用 ifft 构造解析信号
Z = np.zeros(n, dtype=complex)
Z[0] = S[0]
Z[1:n//2] = 2*S[1:n//2]
Z[n//2] = S[n//2]
ana = np.fft.ifft(Z)
amp = np.abs(ana)
ph = np.unwrap(np.angle(ana))
inst = np.diff(ph)/(2*np.pi)*sr   # Hz

# 每 10 ms 统计
hop = 441
P("")
P("per-10ms: amp mean / inst-freq mean  (first 400 blocks from t=0)")
P("blk  t(s)     amp        freq(Hz)")
for k in range(0, 400):
    a = amp[k*hop:(k+1)*hop]; fi = inst[k*hop:(k+1)*hop]
    if len(a)==0: break
    P("%4d %7.3f  %10.1f  %9.2f" % (k, k*hop/sr, a.mean(), np.nanmean(fi)))

# 全局：频率直方图 + 振幅直方图
P("")
good = amp > amp.max()*0.05
P("freq stats on loud region: mean %.3f std %.3f min %.3f max %.3f" % (
    np.nanmean(inst[good]), np.nanstd(inst[good]), np.nanmin(inst[good]), np.nanmax(inst[good])))
P("amp stats: mean %.1f std %.1f min %.1f max %.1f" % (amp[good].mean(), amp[good].std(), amp[good].min(), amp[good].max()))

# 振幅分位
for q in (1,5,25,50,75,95,99):
    P("  amp p%-3d = %.1f" % (q, np.percentile(amp[good], q)))
OUT.close()
print("done")
