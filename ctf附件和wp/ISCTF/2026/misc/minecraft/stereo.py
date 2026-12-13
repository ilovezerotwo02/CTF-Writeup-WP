import wave, numpy as np, sys, os

def load(path):
    w = wave.open(path, 'rb')
    n = w.getnframes(); ch = w.getnchannels(); sr = w.getframerate(); sw = w.getsampwidth()
    raw = w.readframes(n)
    a = np.frombuffer(raw, dtype=np.int16).astype(np.float32)
    if ch > 1:
        a = a.reshape(-1, ch)
    return a, sr, ch

path = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\dy.wav'
a, sr, ch = load(path)
print('shape', a.shape, 'sr', sr)
if ch == 2:
    L, R = a[:,0], a[:,1]
    diff = L - R
    mid = (L + R) / 2
    print('L rms %.1f  R rms %.1f  diff rms %.1f  mid rms %.1f' % (np.sqrt((L**2).mean()), np.sqrt((R**2).mean()), np.sqrt((diff**2).mean()), np.sqrt((mid**2).mean())))
    print('corr %.6f' % np.corrcoef(L, R)[0,1])
    for name, sig in [('diff', diff), ('mid', mid)]:
        out = path.replace('.wav', '_%s.wav' % name)
        w2 = wave.open(out, 'wb'); w2.setnchannels(1); w2.setsampwidth(2); w2.setframerate(sr)
        w2.writeframes(np.clip(sig, -32768, 32767).astype(np.int16).tobytes()); w2.close()
        print('wrote', out, os.path.getsize(out))
