import sys, wave, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

def load(p):
    w = wave.open(p, 'rb')
    n = w.getnframes(); ch = w.getnchannels(); sw = w.getsampwidth()
    d = w.readframes(n); w.close()
    a = np.frombuffer(d, dtype='<i2').astype(np.float64) if sw == 2 else np.frombuffer(d, dtype='<i4').astype(np.float64)
    if ch > 1: a = a.reshape(-1, ch).mean(axis=1)
    return a, 44100

a, sr = load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav')

# 带到 1300-2500，求瞬时频率
X = np.fft.rfft(a)
f = np.fft.rfftfreq(len(a), 1/sr)
X[(f < 1300) | (f > 2500)] = 0
bp = np.fft.irfft(X, len(a))
N = len(bp)
Xb = np.fft.fft(bp)
h = np.zeros(N); h[0] = 1
if N % 2 == 0:
    h[N//2] = 1; h[1:N//2] = 2
else:
    h[1:(N+1)//2] = 2
z = np.fft.ifft(Xb*h)
ph = np.unwrap(np.angle(z))
inst = np.gradient(ph)*sr/(2*np.pi)

# 每 1ms 取中值
k = 44
n2 = len(inst)//k
fi = np.median(inst[:n2*k].reshape(n2, k), axis=1)
am = np.abs(z[:n2*k]).reshape(n2, k).mean(axis=1)
ms = 1000.0
print('frames=%d (1ms) inst range %.0f..%.0f' % (n2, np.percentile(fi,1), np.percentile(fi,99)))

# 每个 1ms 值量化到 0..255（1200->0, 2300->255）
q = np.clip((fi-1200)/(2300-1200)*255, 0, 255).astype(np.uint8)

# SSTV Robot36 / Martin 类：每行 1500us 同步 + 扫描
# 直接把 102-138 的量化值按每行 150ms 排列成图像试几种行长度
for (t0, t1, rows_hint, name) in [
    (102.0, 138.0, None, 'seg102_138'),
    (60.0, 92.0, None, 'seg60_92'),
    (148.0, 180.0, None, 'seg148_180'),
]:
    s = int(t0*ms); e = int(t1*ms)
    seg = q[s:e]
    n = len(seg)
    print('\n%s: %d ms' % (name, n))
    for line_ms in (120, 138, 146, 150, 160, 250, 320):
        nrow = n//line_ms
        if nrow < 5: continue
        img = seg[:nrow*line_ms].reshape(nrow, line_ms)
        Image.fromarray(img).resize((line_ms*3, nrow*3), Image.NEAREST).save(
            r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\%s_L%d.png' % (name, line_ms))
        print('  line=%dms -> %dx%d saved' % (line_ms, line_ms, nrow))
