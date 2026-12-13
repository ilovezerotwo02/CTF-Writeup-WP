#!/usr/bin/env python3
# hfx.py -- nail the HF click-train hypothesis.
# Finding to explain: HF (8.1-16k) discrete tones sit at EXACT multiples of 6.000 Hz
# over a 192.07 s file (df=0.0052Hz), i.e. HF is coherent with period 8000 samples.
# If HF == periodic click train, autocorr(hf) must peak at lag 8000, 16000, ...
import numpy as np
W='/home/zerotwo/isctf4/vs/'
raw=open(W+'out2.wav','rb').read()
pcm=np.frombuffer(raw[44:],dtype='<i2').reshape(-1,2).astype(np.float64)
L=pcm[:,0];R=pcm[:,1];S=(L+R)/2.0;D=(L-R)/2.0
N=len(S);SR=48000.0

def bandpass(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1.0/SR)
    X[(f<lo)|(f>hi)]=0
    return np.fft.irfft(X,n=len(x))

def acf(x,maxlag):
    n=len(x)
    X=np.fft.rfft(x,2*n); a=np.fft.irfft(X*np.conj(X),2*n)[:maxlag+1]
    return a/ (a[0]+1e-30)

for name,x in (('S',S),('D',D)):
    for (lo,hi) in ((8100,16000),(200,3400),(0,100)):
        b=bandpass(x,lo,hi)
        rms=np.sqrt((b*b).mean())
        ac=acf(b,40000)
        seg=ac[2:40000]
        z=(seg-seg.mean())/(seg.std()+1e-30)
        idx=np.argsort(z)[::-1][:12]+2
        print(f"--- {name} band {lo}-{hi} rms {rms:.1f}")
        for i in idx[:12]:
            print(f"     lag {i:6d}  ac {ac[i]:+.4f}  z {z[i-2]:+.2f}  f={SR/i:8.3f}Hz")
        for L8 in (8000,16000,24000,32000,40000):
            print(f"     ac[{L8}] = {ac[L8]:+.4f}")
        print()

# click onset detection on HF envelope
h=bandpass(S,8100,16000)
env=np.abs(h)
# smooth with 48-sample (1ms) box
k=48
c=np.cumsum(np.insert(env,0,0.0))
sm=(c[k:]-c[:-k])/k
thr=np.percentile(sm,99.0)
print("HF envelope: p50 %.1f p95 %.1f p99 %.1f p99.9 %.1f max %.1f  thr %.1f"%(
      np.percentile(sm,50),np.percentile(sm,95),np.percentile(sm,99),
      np.percentile(sm,99.9),sm.max(),thr))
above=sm>thr
# rising edges
edges=np.flatnonzero((~above[:-1])&(above[1:]))+1
print("rising edges above p99:",len(edges))
if len(edges)>1:
    dif=diff=np.diff(edges)
    print("first 40 onset sample idx:",edges[:40].tolist())
    print("first 40 onset times(s):",[round(int(e)/SR,4) for e in edges[:40]])
    print("first 40 diffs (samples):",dif[:40].tolist())
    u,c2=np.unique(dif,return_counts=True)
    o=np.argsort(c2)[::-1][:15]
    print("top diffs:",[(int(u[i]),int(c2[i])) for i in o])
    print("diff stats: min %d p25 %.0f med %.0f p75 %.0f p95 %.0f max %d"%(
        dif.min(),np.percentile(dif,25),np.median(dif),np.percentile(dif,75),
        np.percentile(dif,95),dif.max()))

# per-frame (8000 samples) band energies, 1152 frames
BS=8000; NB=N//BS
print("\nNB =",NB,"remainder",N-NB*BS)
def frameband(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1.0/SR)
    X[(f<lo)|(f>hi)]=0
    return np.fft.irfft(X,n=len(x))
fb={}
for tag,(lo,hi) in (('lf',(0,100)),('mid',(300,3000)),('hf',(8100,16000))):
    b=frameband(S,lo,hi)
    e=np.sqrt((b[:NB*BS].reshape(NB,BS)**2).mean(axis=1))
    fb[tag]=e
    print(f"[{tag}] min {e.min():.1f} max {e.max():.1f} mean {e.mean():.1f} sd {e.std():.1f} cv {e.std()/e.mean():.3f}")
    # bimodality: 2-means separation
    v=np.sort(e); best=None
    for i in range(20,len(v)-20):
        c1=v[:i].mean(); c2=v[i:].mean()
        s1=v[:i].std()+1e-9; s2=v[i:].std()+1e-9
        sep=(c2-c1)/np.sqrt((s1*s1+s2*s2)/2)
        if best is None or sep>best[0]: best=(sep,i,c1,c2)
    print(f"      2-means best sep {best[0]:.3f} at split {best[1]} c1 {best[2]:.1f} c2 {best[3]:.1f}")

# print hf energy as hexglyph grid (12 rows x 96)
def glyphgrid(v,rows=12,cols=96,title=""):
    print("\n"+title)
    q=np.clip((v-v.min())/(v.max()-v.min()+1e-30)*15,0,15).astype(int)
    for r in range(rows):
        line="".join("0123456789abcdef"[q[r*cols+c]] for c in range(cols))
        print(f"  {r*cols:4d} {line}")
glyphgrid(fb['hf'],title="HF(8.1-16k) per-8000-frame energy, 1152 frames, rows of 96, 0..f")
glyphgrid(fb['lf'],title="LF(0-100) per-frame energy")
glyphgrid(fb['mid'],title="MID(300-3k) per-frame energy")

# binarized HF (median) as #/. with 8-frame grouping for readability
for tag in ('hf','lf','mid'):
    e=fb[tag]; thr=np.median(e); bits=(e>thr).astype(int)
    print(f"\n{tag} binarized at median ({thr:.1f}), ones {bits.sum()}/{len(bits)}:")
    s=""
    for i,b in enumerate(bits):
        s+= "#" if b else "."
        if (i+1)%120==0: print("   "+s); s=""
    if s: print("   "+s)
