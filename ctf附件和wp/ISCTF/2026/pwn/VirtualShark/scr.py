#!/usr/bin/env python3
# scr.py -- speech-scrambler attacks: spectral inversion, frequency shift, resample,
#          time reversal; judged quantitatively by F0 periodicity strength.
import numpy as np

W='/home/zerotwo/isctf4/vs/'
raw=open(W+'out2.wav','rb').read()
pcm=np.frombuffer(raw[44:],dtype='<i2').reshape(-1,2).astype(np.float64)
L=pcm[:,0];R=pcm[:,1];S=(L+R)/2.0;D=(L-R)/2.0
N=len(S);SR=48000.0

def hp(x,lo,sr=SR):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1.0/sr)
    m=1/(1+np.exp(-(f-lo)/(lo*0.03+0.3)))
    return np.fft.irfft(X*m,n=len(x))

def f0_strength(x,sr,t0=5.0,dur=1.0,lo=60,hi=400):
    """normalised autocorr peak in pitch range -> how periodic (speech-like)"""
    a=int(t0*sr); seg=x[a:a+int(dur*sr)]
    if len(seg)<1000: return 0.0,0.0
    seg=seg-seg.mean()
    n=len(seg); nf=1<<(2*n-1).bit_length()
    X=np.fft.rfft(seg,nf); ac=np.fft.irfft(X*np.conj(X),nf)[:int(sr/lo)+2]
    ac=ac/ac[0]
    i0=int(sr/hi); i1=int(sr/lo)
    k=int(np.argmax(ac[i0:i1]))+i0
    return float(ac[k]), sr/k

def report(tag,x,times=(5,30,60,100,150)):
    vals=[]
    for t in times:
        a,p=f0_strength(x,SR,t0=t)
        vals.append(a)
    print(f"  {tag:46s} F0-ac peaks {['%.3f'%v for v in vals]}  mean {np.mean(vals):+.4f}")
    return float(np.mean(vals))

print("=== baseline ===")
base=report("S raw",S)
baseh=report("S hp200",hp(S,200))

print("\n=== spectral inversion  x'(f) = X(fc - f)  (mirror about fc) ===")
X=np.fft.rfft(S); f=np.fft.rfftfreq(N,1.0/SR)
results=[]
for fc in list(range(200,8001,100)):
    # build mirrored spectrum: for output freq g in [0, fc], take X(fc-g)
    g=f.copy()
    src=fc-g
    valid=(src>=0)&(src<=SR/2)
    out=np.zeros_like(X)
    idx=np.clip(np.round(src/(SR/N)).astype(int),0,len(X)-1)
    out[valid]=X[idx[valid]]
    y=np.fft.irfft(out,n=N)
    y=hp(y,200)
    v=report(f"invert fc={fc}",y,times=(30,60))
    results.append((v,fc))
results.sort(reverse=True)
print("  TOP inversion fc:",[(round(v,4),fc) for v,fc in results[:8]])

print("\n=== frequency SHIFT (down-convert by f0) ===")
res2=[]
for f0c in list(range(100,4001,100)):
    # shift spectrum down by f0c: y has X(f+f0c)
    out=np.zeros_like(X)
    src=f+f0c
    valid=src<=SR/2
    idx=np.clip(np.round(src/(SR/N)).astype(int),0,len(X)-1)
    out[valid]=X[idx[valid]]
    y=np.fft.irfft(out,n=N)
    y=hp(y,200)
    v=report(f"shift -{f0c}",y,times=(30,60))
    res2.append((v,f0c))
res2.sort(reverse=True)
print("  TOP shift:",[(round(v,4),c) for v,c in res2[:8]])

print("\n=== resample rate variants (interpret 48k data at other rates) ===")
for r in [8000,11025,12000,16000,22050,24000,32000,44100]:
    k=int(SR/r)
    if k<1: continue
    y=S[::k] if k>1 else S
    y=hp(y,200,sr=r)
    v=[]
    for t in (30,60):
        a,p=f0_strength(y,r,t0=t)
        v.append(a)
    print(f"  as {r:6d}Hz  F0-ac {['%.3f'%q for q in v]} mean {np.mean(v):+.4f}")

print("\n=== time reversal / inversion ===")
report("S reversed",hp(S[::-1],200),times=(30,60))
report("-S",hp(-S,200),times=(30,60))
report("D",hp(D,200),times=(30,60))

print("\n=== playback-rate=6x (i.e. treat as 8kHz) then pitch check at 8k ===")
y=S[::6]
y=hp(y,200,sr=8000)
v=[]
for t in (5,10,20):
    a,p=f0_strength(y,8000,t0=t)
    v.append(a); print(f"   t={t}s F0 {p:.1f}Hz ac {a:.3f}")
print("  mean",np.mean(v))
