import sys, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
from PIL import Image

img = np.load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\hi\faximg.npy')  # (rows,1000)
bw = (img > 0.60).astype(float)
prof = bw.mean(axis=0)          # 每列墨量
prof = prof - prof.mean()

# 自相关找周期
best = []
for lag in range(200, 900):
    a1 = prof[:-lag]; a2 = prof[lag:]
    c = float(np.dot(a1, a2)/np.sqrt(np.dot(a1,a1)*np.dot(a2,a2)))
    best.append((c, lag))
best.sort(reverse=True)
print('top autocorr lags:')
for c, lag in best[:12]:
    print('   lag=%3d  corr=%.4f' % (lag, c))
