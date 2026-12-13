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

# 1) 在 2200-2450 带内精确定位中心频率：取 102-138s（快区）做长 FFT
s, e = int(102*sr), int(138*sr)
seg = a[s:e] - a[s:e].mean()
w = np.blackman(len(seg))
S = np.abs(np.fft.rfft(seg*w)); fr = np.fft.rfftfreq(len(seg), 1/sr)
m = (fr > 2100) & (fr < 2600)
i = np.argmax(S[m]); f0 = fr[m][i]
print('band peak = %.3f Hz' % f0)
# 看该带内的峰列表
sub = S[m]; subf = fr[m]
loc = [(sub[j], subf[j]) for j in range(2, len(sub)-2) if sub[j] == sub[j-2:j+3].max()]
loc.sort(reverse=True)
print('peaks in 2100-2600:')
for v, ff in loc[:10]:
    print('   %.2f Hz  %.1f dB' % (ff, 20*np.log10(v/loc[0][0])))

# 2) 窄带 Goertzel 包络，1ms 步长，3ms 窗
for FW in (f0, 2233.0, 2270.0, 2222.0):
    win = int(0.003*sr); hop = 44
    nf = (N-win)//hop
    tt = np.arange(win)/sr
    c = np.exp(-2j*np.pi*FW*tt)
    env = np.zeros(nf)
    for k in range(nf):
        env[k] = abs(np.dot(a[k*hop:k*hop+win], c))/win
    p50, p90, p99 = np.percentile(env, [50, 90, 99])
    print('\nFW=%.2f  mean=%.1f p50=%.1f p90=%.1f p99=%.1f max=%.1f' % (FW, env.mean(), p50, p90, p99, env.max()))
    # 双峰检查
    h, ed = np.histogram(env, bins=40)
    top = np.argsort(h)[::-1][:6]
    print('  hist top: ' + ', '.join('[%.0f-%.0f]:%d' % (ed[t], ed[t+1], h[t]) for t in sorted(top)))
