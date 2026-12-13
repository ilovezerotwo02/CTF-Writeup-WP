import sys, wave
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\deep4.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s+"\n")

def load_wav(p):
    w = wave.open(p, "rb"); sr=w.getframerate(); n=w.getnframes(); ch=w.getnchannels()
    a = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float64)
    if ch>1: a = a.reshape(-1,ch).mean(axis=1)
    return a, sr

for name, path in (("ham", r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav"),
                   ("dy",  r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\dy.wav")):
    x, sr = load_wav(path)
    n = len(x)
    P("="*70)
    P(name, "n=%d sr=%d dur=%.2f" % (n, sr, n/sr))
    # 全长 FFT，Blackman-Harris 窗抑制泄漏
    w = np.blackman(n)
    S = np.abs(np.fft.rfft(x*w))
    f = np.fft.rfftfreq(n, 1.0/sr)
    # 只看 200 Hz 以上（去 DC/低频隆隆）
    sel = f > 200
    Ss = S[sel]; fs = f[sel]
    # 相对最大值 dB
    db = 20*np.log10(Ss/Ss.max() + 1e-12)
    # 取局部极大的 top 60
    idx = np.argsort(Ss)[::-1]
    picked = []
    for i in idx:
        if Ss[i] < Ss.max()*1e-6: break
        if all(abs(fs[i]-p) > 3.0 for p in picked):
            picked.append(fs[i])
        if len(picked) >= 60: break
    picked.sort()
    P("top distinct peaks (freq Hz, rel dB):")
    for p in picked:
        i = np.searchsorted(fs, p)
        P("   %12.4f  %8.2f dB" % (p, db[i]))

    # 精确打印 1500-1600 与 1880-1935 内的峰
    for lo, hi in ((1480, 1620), (1860, 1960)):
        m = (f >= lo) & (f <= hi)
        if not m.any(): continue
        subm = S[m]; subf = f[m]
        k = subm.argmax()
        P("  band %d-%d: strongest %.4f Hz  rel %.2f dB" % (lo, hi, subf[k], 20*np.log10(subm[k]/Ss.max())))
        # 相邻 ±60 Hz 内的次峰
        loc = [(subf[j], 20*np.log10(subm[j]/Ss.max()))
               for j in range(1, len(subm)-1)
               if subm[j] > subm[j-1] and subm[j] > subm[j+1] and subm[j] > Ss.max()*1e-5]
        P("   local maxima in band: %d" % len(loc))
        for ff, dd in loc[:40]:
            P("      %.4f  %.2f dB" % (ff, dd))
OUT.close()
print("done")
