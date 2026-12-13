#!/usr/bin/env python3
# align.py -- never-tested basic container transforms:
#  (a) byte-swapped 16-bit PCM (endianness wrong)
#  (b) 1-byte / 1-bit misaligned data start
#  (c) self-similarity at huge lags (half of file, thirds)
#  (d) reinterpret data as 8-bit / 32-bit
import numpy as np
W='/home/zerotwo/isctf4/vs/'
raw=open(W+'out2.wav','rb').read()
body=raw[44:]
print("body bytes",len(body))
SR=48000

def stats(x,name,sr=SR):
    x=np.asarray(x,dtype=np.float64)
    if x.size==0: return
    rms=np.sqrt((x*x).mean()); pk=np.abs(x).max()
    z=(x==0).mean()
    # crude "is it speech": energy 100-3400 vs total
    n=min(len(x),1<<20)
    X=np.abs(np.fft.rfft(x[:n]*np.hanning(n)))**2
    f=np.fft.rfftfreq(n,1/sr)
    tot=X.sum()
    lo=X[(f>=100)&(f<3400)].sum()/tot
    vlo=X[f<100].sum()/tot
    hi=X[f>=8000].sum()/tot
    print(f"{name:26s} n={x.size:9d} rms={rms:11.2f} peak={pk:10.1f} zerofrac={z:.4f} "
          f"%<100Hz={vlo*100:6.2f} %100-3400={lo*100:6.2f} %>8k={hi*100:6.2f}")

# (a) normal & byteswapped
i16=np.frombuffer(body[:len(body)//2*2],dtype='<i2')
stats(i16.astype(np.float64),"LE int16 (current)")
sw=((i16.astype(np.int32)>>8)&0xFF)|((i16&0xFF)<<8)
sw=(sw-65536*(sw>=32768))
stats(sw.astype(np.float64),"byte-swapped BE int16")

# (b) misaligned starts
for off in (1,2,3,4,5,6,7):
    a=np.frombuffer(body[off:off+ (len(body)-off)//2*2],dtype='<i2')
    stats(a[:2000000].astype(np.float64),f"LE off+{off}")

# (c) huge-lag self similarity on S
S=(i16.reshape(-1,2)[:,0].astype(np.float64)+i16.reshape(-1,2)[:,1].astype(np.float64))/2
N=len(S)
print(f"\nN frames {N}")
# use FFT autocorr on a decimated version to keep it fast
dec=16
Sd=S[::dec]
Sd=Sd-Sd.mean()
n=len(Sd)
F=np.fft.rfft(Sd,2*n)
ac=np.fft.irfft(F*np.conj(F))[:n]
ac/=ac[0]
print("decimated autocorr at large lags (dec=16, so lag*16 samples):")
for frac in (0.5,1/3,2/3,0.25,0.75,1/6,1/12):
    L=int(n*frac)
    if L<n:
        print(f"  frac {frac:.4f} lag_samp {L*dec:9d} t={L*dec/SR:8.2f}s ac={ac[L]:+.5f}")
# top peaks beyond 1 second
lo=int(SR*1.0/dec)
seg=np.abs(ac[lo:])
top=np.argsort(-seg)[:12]
print("  top |ac| lags >1s:", [(int((lo+i)*dec), round(float(ac[lo+i]),5)) for i in top])

# (d) other interpretations
stats(np.frombuffer(body[:len(body)],dtype=np.uint8).astype(np.float64)-127.5,"uint8 as samples")
n4=len(body)//4*4
stats(np.frombuffer(body[:n4],dtype='<i4').astype(np.float64),"LE int32")
stats(np.frombuffer(body[:n4],dtype='<f4').astype(np.float64),"LE float32")

# (e) is R a filtered L? fit R = conv(L, h) for small h
Lc=i16.reshape(-1,2)[:,0].astype(np.float64)
Rc=i16.reshape(-1,2)[:,1].astype(np.float64)
n=1<<20
seg=slice(0,n)
A=np.stack([Lc[seg]]+[np.roll(Lc, k)[seg] for k in (-2,-1,1,2)],1)
coef,res,rank,sv=np.linalg.lstsq(A,Rc[seg],rcond=None)
pred=A@coef
print(f"\nR ~= sum c_k L[t+k] over k=-2..2: coef {np.round(coef,5).tolist()}")
print(f"  resid rms {np.sqrt(((Rc[seg]-pred)**2).mean()):.2f} vs R rms {np.sqrt((Rc[seg]**2).mean()):.2f}")
