import sys, wave, re
import numpy as np
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\ham6.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

path = r"D:\桌面\笔记\src\isctf\misc\minecraft\assets\ham.wav"
w = wave.open(path, "rb"); sr = w.getframerate(); n = w.getnframes()
a = np.frombuffer(w.readframes(n), dtype="<i2").astype(np.float64); w.close()
P("sr=%d n=%d dur=%.3f" % (sr, n, n/sr))

F1, F2 = 1549.9102, 1901.5415
W = int(0.40*sr); H = int(0.05*sr)
ts = np.arange(W)
cols = [np.sin(2*np.pi*F1*ts/sr), np.cos(2*np.pi*F1*ts/sr),
        np.sin(2*np.pi*F2*ts/sr), np.cos(2*np.pi*F2*ts/sr)]
M = np.stack(cols, axis=1)          # W x 4
Minv = np.linalg.pinv(M)

res = np.zeros(n)
amp_log = []
nf = (n - W)//H
for i in range(nf):
    s0 = i*H
    seg = a[s0:s0+W]
    coef, *_ = np.linalg.lstsq(M, seg, rcond=None)
    fit = M @ coef
    res[s0:s0+W] = seg - fit
    amp_log.append((np.hypot(coef[0], coef[1]), np.hypot(coef[2], coef[3])))

sig_rms = float(np.sqrt((a**2).mean()))
res_rms = float(np.sqrt((res**2).mean()))
P("signal rms = %.3f" % sig_rms)
P("residual rms = %.6f  (SNR = %.2f dB)" % (res_rms, 20*np.log10(sig_rms/max(res_rms, 1e-9))))
P("residual max abs = %.3f" % float(np.abs(res).max()))

# residual spectrum: any third tone?
seg = res[int(10*sr):int(10*sr)+int(20*sr)]
win = np.blackman(len(seg))
sp = np.abs(np.fft.rfft(seg*win))
fr = np.fft.rfftfreq(len(seg), 1/sr)
top = np.argsort(sp)[-15:][::-1]
P("\nresidual top-15 spectral peaks (10-30 s):")
for i in top:
    P("  %9.3f Hz   %.2f dB" % (fr[i], 20*np.log10(max(sp[i], 1e-12))))

# residual LSB
r = res.astype(np.int64)
P("\nresidual LSB ones ratio = %.6f" % float((r & 1).mean()))
bits = (r & 1).astype(np.uint8)
nby = len(bits)//8
b = np.packbits(bits[:nby*8]).tobytes()
P("residual LSB bytes = %d   first64 = %r" % (len(b), b[:64]))
P("printable runs = %r" % (re.findall(rb"[\x20-\x7e]{5,}", b)[:30],))
for kw in (b"ISCTF", b"flag", b"Part", b"Your_Own", b"C0mpl"):
    P("  kw %-10s %d" % (kw.decode(), b.count(kw)))

# also: residual quantized to sign bits
sgn = (res > 0).astype(np.uint8)
nby2 = len(sgn)//8
b2 = np.packbits(sgn[:nby2*8]).tobytes()
P("\nresidual sign-bit bytes = %d  first64 = %r" % (len(b2), b2[:64]))
P("printable = %r" % (re.findall(rb"[\x20-\x7e]{5,}", b2)[:20],))

# amplitude envelope of A1 and A2 over time: any slow modulation?
a1 = np.array([x[0] for x in amp_log]); a2 = np.array([x[1] for x in amp_log])
P("\nA1 mean=%.4f std=%.4f min=%.6f max=%.4f" % (a1.mean(), a1.std(), a1.min(), a1.max()))
P("A2 mean=%.4f std=%.4f min=%.6f max=%.4f" % (a2.mean(), a2.std(), a2.min(), a2.max()))
P("A1+A2 mean=%.4f std=%.6f cv=%.6f" % ((a1+a2).mean(), (a1+a2).std(), (a1+a2).std()/(a1+a2).mean()))
OUT.close()
