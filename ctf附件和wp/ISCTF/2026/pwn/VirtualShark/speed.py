#!/usr/bin/env python3
# speed.py -- test the "slowed-down audio" hypothesis.
# If 48k content was saved with a LOWER declared rate (e.g. 8000), playback is slowed
# by 48000/rate and pitch drops by the same factor. Undo = decimate with ideal lowpass.
# Metric: median normalised autocorr pitch peak over many windows (speech >> 0.5).
import numpy as np
W='/home/zerotwo/isctf4/vs/'
raw=open(W+'out2.wav','rb').read()
pcm=np.frombuffer(raw[44:],dtype='<i2').reshape(-1,2).astype(np.float64)
L=pcm[:,0];R=pcm[:,1];S=(L+R)/2.0;D=(L-R)/2.0
N=len(S);SR=48000.0

def resample_ideal(x,factor):
    """speed up by `factor`: output length N/factor, ideal anti-alias lowpass."""
    n=len(x)
    no=int(n//factor)
    X=np.fft.rfft(x)
    keep=no//2+1
    Y=np.zeros(keep,dtype=complex)
    k=min(keep,len(X))
    Y[:k]=X[:k]
    return np.fft.irfft(Y,n=no)*(no/n)

def f0stat(x,sr,nwin=24,lo=60,hi=400,win=0.06):
    """median autocorr peak over nwin windows of `win` seconds"""
    w=int(win*sr); acs=[]; f0s=[]
    if w<64: return 0,0,0
    starts=np.linspace(0,len(x)-w-1,nwin).astype(int)
    for a in starts:
        seg=x[a:a+w]
        seg=seg-seg.mean()
        e=np.sqrt((seg*seg).mean())
        if e<1e-6: continue
        nf=1<<(2*w-1).bit_length()
        X=np.fft.rfft(seg,nf); ac=np.fft.irfft(X*np.conj(X),nf)[:int(sr/lo)+2]
        if ac[0]<=0: continue
        ac=ac/ac[0]
        i0=max(2,int(sr/hi)); i1=min(len(ac)-1,int(sr/lo))
        if i1<=i0+1: continue
        k=int(np.argmax(ac[i0:i1]))+i0
        acs.append(ac[k]); f0s.append(sr/k)
    if not acs: return 0,0,0
    acs=np.array(acs); f0s=np.array(f0s)
    iqr=np.percentile(f0s,75)-np.percentile(f0s,25)
    return float(np.median(acs)), float(np.median(f0s)), float(iqr/max(1e-9,np.median(f0s)))

def bands(x,sr):
    X=np.abs(np.fft.rfft(x))**2; f=np.fft.rfftfreq(len(x),1.0/sr)
    tot=X.sum()+1e-30
    out=[]
    for lo,hi in ((0,100),(100,300),(300,1000),(1000,3000),(3000,8000)):
        m=(f>=lo)&(f<hi)
        out.append(100*X[m].sum()/tot)
    return out

print("factor  outlen   sr_eff   medAC   medF0   F0iqr   band% (0-100,100-300,300-1k,1k-3k,3k-8k)")
print("-"*104)
m0,fo,ir=f0stat(S,SR)
print(f"  1.0  {N:8d} {SR:8.0f}  {m0:.3f}  {fo:6.1f}  {ir:5.2f}   {['%.1f'%b for b in bands(S,SR)]}")

best=[]
for f in (2,2.4,3,4,4.8,5,6,7,8,9,10,12,16):
    for tag in ('S','L'):
        x={'S':S,'L':L}[tag]
        y=resample_ideal(x,f)
        sre=SR/f
        # decimated signal: to have a natural sr, we treat it as sr=sre and let analysis use full band
        m,fo,ir=f0stat(y,sre)
        b=bands(y,sre)
        print(f"  {f:4.1f} {len(y):8d} {sre:8.0f}  {m:.3f}  {fo:6.1f}  {ir:5.2f}   {['%.1f'%v for v in b]}   [{tag}]")
        best.append((m,f,tag,fo,ir))
        
print("\n=== TOP by median autocorr ===")
for m,f,tag,fo,ir in sorted(best,reverse=True)[:8]:
    print(f"  ac {m:.3f}  factor {f}  {tag}  F0 {fo:.1f}Hz  iqr {ir:.2f}")

print("\n=== also test D at 6x (side channel) ===")
y=resample_ideal(D,6); m,fo,ir=f0stat(y,8000.0); print(f"  D 6x: ac {m:.3f} F0 {fo:.1f} iqr {ir:.2f}")
y=resample_ideal(D,3); m,fo,ir=f0stat(y,16000.0); print(f"  D 3x: ac {m:.3f} F0 {fo:.1f} iqr {ir:.2f}")

print("\n=== slow-down also implies ENERGY SHIFT: check where energy sits at 6x ===")
y=resample_ideal(S,6)
print("  S 6x bands:", ['%.2f'%b for b in bands(y,8000.0)])
print("  S 1x bands:", ['%.2f'%b for b in bands(S,48000.0)])
