import wave, numpy as np, sys

path = sys.argv[1]; f0 = float(sys.argv[2]); f1 = float(sys.argv[3])
w = wave.open(path, 'rb')
n = w.getnframes(); ch = w.getnchannels(); sr = w.getframerate()
a = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32)
if ch > 1: a = a.reshape(-1, ch).mean(axis=1)
print('sr', sr, 'dur %.3f' % (len(a)/sr))

# bandpass via FFT of whole signal
A = np.fft.rfft(a)
freqs = np.fft.rfftfreq(len(a), 1/sr)
mask = (freqs >= f0) & (freqs <= f1)
print('bins in band', mask.sum(), '-> widths', freqs[mask][:5], freqs[mask][-5:])
B = np.zeros_like(A); B[mask] = A[mask]
y = np.fft.irfft(B, len(a))
print('band rms %.2f vs full rms %.2f' % (np.sqrt((y**2).mean()), np.sqrt((a**2).mean())))

# magnitude envelope at fine time resolution
win = 512; hop = 128
hann = np.hanning(win)
nf = (len(y)-win)//hop
env = np.empty(nf)
for i in range(nf):
    env[i] = np.abs(y[i*hop:i*hop+win]).mean()
print('env frames', nf, 'fps %.2f' % (sr/hop))
print('env min %.3f max %.3f mean %.3f median %.3f' % (env.min(), env.max(), env.mean(), np.median(env)))
np.save(path+'.env.npy', env)
print('first 80 env:', np.round(env[:80], 1))
print('hist:', np.histogram(env, bins=20)[0])
