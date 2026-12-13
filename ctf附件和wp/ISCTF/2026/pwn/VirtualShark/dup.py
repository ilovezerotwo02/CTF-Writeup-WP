#!/usr/bin/env python3
# dup.py -- was the 48 kHz signal made by REPLICATING samples from a lower rate?
# If s[k*n + r] are identical for r in 0..n-1, upsampling was nearest-neighbour /
# zero-order hold, and the exact low-rate original can be recovered losslessly.
import numpy as np
W='/home/zerotwo/isctf4/vs/'
raw=open(W+'out2.wav','rb').read()
pcm=np.frombuffer(raw[44:],dtype='<i2').reshape(-1,2)
L=pcm[:,0].astype(np.int32); R=pcm[:,1].astype(np.int32)
S=(L+R)//2; D=(L-R)//2
N=len(L)
print("N =",N)
for name,x in (('L',L),('R',R),('S',S),('D',D)):
    for n in (2,3,4):
        for off in range(n):
            a=x[off::n]
            m=len(a)-1
            if n==1: continue
            # fraction of consecutive groups that are all-equal
            if n==2:
                eq=(x[off::2][:m]==x[off+1::2][:m]).mean()
            elif n==3:
                eq=((x[off::3][:m]==x[off+1::3][:m])&(x[off::3][:m]==x[off+2::3][:m])).mean()
            else:
                eq=((x[off::4][:m]==x[off+1::4][:m])&(x[off::4][:m]==x[off+2::4][:m])&(x[off::4][:m]==x[off+3::4][:m])).mean()
            print(f"  {name} n={n} off={off}: all-equal frac {eq:.6f}")
    print()
# also: how much of the signal is EXACTLY piecewise constant over 3?
for n in (2,3,4):
    d=np.abs(np.diff(L[:N//n*n].reshape(-1,n),axis=1)).sum(axis=1)
    print(f"n={n}: frac of groups with zero internal variation = {(d==0).mean():.6f}; mean |diff| within group = {np.abs(np.diff(L[:N//n*n].reshape(-1,n),axis=1)).mean():.2f}")

# If not duplication, is it band-limited interpolation? check spectral nulls / images
print("\n--- check for spectral IMAGES above 16.5k (would indicate zero-stuffing upsampling) ---")
X=np.abs(np.fft.rfft(L.astype(np.float64)))
f=np.fft.rfftfreq(N,1/48000.0)
for lo,hi in ((16000,16500),(16500,17000),(17000,18000),(18000,20000),(20000,22000),(22000,24000)):
    m=(f>=lo)&(f<hi)
    print(f"  {lo}-{hi} Hz: mean|X| {X[m].mean():.3e}  max {X[m].max():.3e}  (rel to 0-8k mean {X[f<8000].mean():.3e})")

# ratio test: energy at 24000-f vs f (imaging would create mirror pairs)
print("\n--- mirror symmetry: does |X(f)| ~ |X(24000-f)| above 8k? ---")
for f0 in (8500,9000,9500,10000,11000,12000,14000):
    i=int(f0/(48000/N)); j=int((24000-f0)/(48000/N))
    print(f"  f={f0:6d} |X|={X[i]:.3e}   f={24000-f0:6d} |X|={X[j]:.3e}   corr-ish ratio {X[i]/max(1,X[j]):.3f}")
