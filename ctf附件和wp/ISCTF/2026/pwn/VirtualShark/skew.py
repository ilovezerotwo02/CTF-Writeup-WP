#!/usr/bin/env python3
# skew.py -- precisely find the true line period via 2D shear optimisation
# The image shows diagonal streaks => the assumed width w is slightly wrong.
# Strategy: for a fine sweep of w, compute the "row coherence" = mean corr(row_i, row_i+1).
# A correct w gives a sharp peak. Search w in a continuous range using resampling.
import numpy as np, zlib, struct

W='/home/zerotwo/isctf4/vs/'
raw=open(W+'out2.wav','rb').read()
pcm=np.frombuffer(raw[44:],dtype='<i2').reshape(-1,2).astype(np.float64)
L=pcm[:,0];R=pcm[:,1];S=(L+R)/2.0;D=(L-R)/2.0
N=len(S)
SR=48000.0
print("N",N)

# work on a band-limited version to reduce bass dominance: 300-3400 Hz (speech band) and 200-6000
def bp(x,lo,hi,sr=SR):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1.0/sr)
    m=np.ones_like(f)
    m*=(1/(1+np.exp(-(f-lo)/(lo*0.02+0.5))))
    m*=(1/(1+np.exp((f-hi)/(hi*0.02+0.5)))
          if False else 1/(1+np.exp((f-hi)/(hi*0.02+0.5))))
    return np.fft.irfft(X*m,n=len(x))

def rowcoherence(x, w, nrows=400, width=None):
    """mean normalised correlation between consecutive rows at width w (float)"""
    if width is None: width=int(w)
    rows=[]
    for i in range(nrows):
        st=int(round(i*w))
        seg=x[st:st+width]
        if len(seg)<width: break
        seg=seg-seg.mean()
        s=seg.std()
        if s<1e-9: continue
        rows.append(seg/s)
    if len(rows)<10: return -9
    A=np.array(rows)
    c=(A[1:]*A[:-1]).mean()
    return float(c)

print("\n=== coarse sweep of line width w (S, 200-6000Hz band) ===")
xh=bp(S,200,6000)
best=(-9,None)
for w in range(7800,8250,2):
    c=rowcoherence(xh,float(w),nrows=300)
    if c>best[0]: best=(c,w)
    if w%50==0: print(f"  w={w:6d} rowcorr {c:+.5f}")
print("  coarse best",best)

print("\n=== fine sweep around best ===")
c0=best[1]
best2=(-9,None)
for i in range(-300,301):
    w=c0+i*0.25
    c=rowcoherence(xh,w,nrows=250)
    if c>best2[0]: best2=(c,w)
print("  fine best",best2)
print("\n=== top 10 wide-scan candidates (step 0.5) ===")
res=[]
for i in range(-400,401,2):
    w=c0+i*0.5
    res.append((rowcoherence(xh,w,nrows=200),w))
res.sort(reverse=True)
for c,w in res[:10]:
    print(f"   w={w:9.3f} rowcorr {c:+.5f}")

# also test on other bands / channels
print("\n=== cross-check best widths on other views ===")
for nm,x in [("S",S),("D",D),("L",L),("R",R)]:
    for lo,hi in [(80,8000),(200,4000),(500,3400)]:
        xb=bp(x,lo,hi)
        c=rowcoherence(xb,best2[1],nrows=250)
        c2=rowcoherence(xb,best[1],nrows=250)
        print(f"  {nm} {lo}-{hi}: @w={best2[1]:.2f} c={c:+.5f}   @w={best[1]} c={c2:+.5f}")
