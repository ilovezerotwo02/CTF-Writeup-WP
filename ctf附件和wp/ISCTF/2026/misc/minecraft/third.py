import sys, wave, numpy as np
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def load(p):
    w = wave.open(p, 'rb'); n = w.getnframes(); ch = w.getnchannels()
    d = w.readframes(n); w.close()
    a = np.frombuffer(d, dtype='<i2').astype(np.float64)
    if ch > 1: a = a.reshape(-1, ch).mean(axis=1)
    return a, 44100

a, sr = load(r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav')
N = len(a)

# 1) 在几个时间点做 4 s 高分辨率 FFT，列出所有窄带峰
def peaks_at(t0, dur=4.0, topn=14):
    s = int(t0*sr); e = min(N, s+int(dur*sr))
    seg = a[s:e]
    seg = seg - seg.mean()
    w = np.blackman(len(seg))
    S = np.abs(np.fft.rfft(seg*w))
    fr = np.fft.rfftfreq(len(seg), 1/sr)
    m = (fr > 60) & (fr < 8000)
    S2 = S[m]; f2 = fr[m]
    # 局部极大
    out = []
    for i in range(2, len(S2)-2):
        if S2[i] == S2[i-2:i+3].max():
            out.append((S2[i], f2[i]))
    out.sort(reverse=True)
    mx = out[0][0]
    keep = []
    for v, f in out:
        if any(abs(f-g) < 12 for _, g in keep): continue
        keep.append((v, f))
        if len(keep) >= topn: break
    return [(f, 20*np.log10(v/mx)) for v, f in keep]

for t0 in (5, 30, 70, 110, 160, 200, 240):
    print('\n=== t=%.0fs ===' % t0)
    for f, db in peaks_at(t0):
        print('  %8.2f Hz  %7.1f dB' % (f, db))

# 2) 对候选频率做全长包络（0.5 s 窗 Goertzel），看是否恒定
def goertzel_env(f0, win_s=0.25, hop_s=0.05):
    win = int(win_s*sr); hop = int(hop_s*sr)
    n = (N-win)//hop
    tt = np.arange(win)/sr
    c = np.exp(-2j*np.pi*f0*tt)
    out = np.zeros(n)
    for i in range(n):
        seg = a[i*hop:i*hop+win]
        out[i] = np.abs(np.dot(seg, c))/win
    return out, hop/sr

print('\n\n===== envelope of each candidate =====')
for f0 in (1204.9, 1549.91, 1901.54, 2233.0, 630.0, 885.0):
    env, dt = goertzel_env(f0)
    print('f0=%.2f  mean=%.1f  p10=%.1f p50=%.1f p90=%.1f max=%.1f  cv=%.3f' %
          (f0, env.mean(), np.percentile(env,10), np.percentile(env,50),
           np.percentile(env,90), env.max(), env.std()/max(env.mean(),1e-9)))
