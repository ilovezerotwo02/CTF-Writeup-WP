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
F1, F2 = 1549.9102, 1901.5415

# 用 Goertzel 逐 1ms 窗口比较两频点能量
hop = 44
win = 176      # 4 ms
nf = (len(a)-win)//hop
n = np.arange(win)
c1 = np.exp(-2j*np.pi*F1*n/sr); c2 = np.exp(-2j*np.pi*F2*n/sr)
e1 = np.zeros(nf); e2 = np.zeros(nf)
for i in range(nf):
    seg = a[i*hop:i*hop+win]
    e1[i] = abs((seg*c1).sum()); e2[i] = abs((seg*c2).sum())
diff = e1-e2
# 平滑 5ms 中值，抑制抖动
print('frames=%d' % nf)
print('e1 mean=%.0f e2 mean=%.0f' % (e1.mean(), e2.mean()))
d = diff/np.maximum(e1+e2, 1e-9)
h, ed = np.histogram(d, bins=40)
print('normalized diff hist:')
for i in range(40):
    if h[i] > nf*0.005: print('  %.3f..%.3f : %d (%.2f%%)' % (ed[i], ed[i+1], h[i], 100*h[i]/nf))
bit = (d > 0).astype(np.uint8)   # 1 = F1 主导
print('F1 frac=%.4f' % bit.mean())

# 渲染成图：每行 5 秒
seg_s = 5.0
per = int(seg_s*1000)
rows = int(np.ceil(nf/per))
W = per
img = np.zeros((rows, W, 3), dtype=np.uint8)
for r_ in range(rows):
    s = r_*per; e = min(s+per, nf)
    if e <= s: break
    b = bit[s:e]
    img[r_, :len(b), 0] = np.where(b == 1, 255, 20)
    img[r_, :len(b), 1] = np.where(b == 1, 255, 20)
    img[r_, :len(b), 2] = np.where(b == 1, 30, 20)
im = Image.fromarray(img)
im = im.resize((W, rows*4), Image.NEAREST)
out = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\ham_bits.png'
im.save(out)
print('saved %s  %dx%d  (rows=%d, 5s/row)' % (out, im.width, im.height, rows))

np.save(r'D:\桌面\笔记\src\isctf\misc\minecraft\ham_bit.npy', bit)
