#!/usr/bin/env python3
# scr2.py -- hunt for segment-scrambling structure in the mid/side channel D=L-R
#   tests: zero-position modularity, boundary discontinuity scan, spectral flux
#   periodicity, even/odd deinterleave, bit/nibble reversal.
import numpy as np
W='/home/zerotwo/isctf4/vs/'
raw=open(W+'out2.wav','rb').read()
pcm=np.frombuffer(raw[44:],dtype='<i2').reshape(-1,2)
Li=pcm[:,0].astype(np.int64);Ri=pcm[:,1].astype(np.int64)
N=len(Li);SR=48000
S=(Li+Ri)//2; D=Li-Ri          # integer mid/side
print(f"N={N}")

print("\n=== (1) exact-zero positions modularity (D and S) ===")
for tag,x in (("D",D),("S",S),("L",Li)):
    z=np.nonzero(x==0)[0]
    print(f"  {tag}: {len(z)} zeros ({100*len(z)/N:.3f}%)")
    if len(z)>10:
        d=np.diff(z)
        u,c=np.unique(d,return_counts=True)
        top=sorted(zip(c,u),reverse=True)[:8]
        print(f"     gap top: {[(int(a),int(b)) for a,b in top]}")
        for L in (8000,4000,2000,1000,1152,384,256,128):
            ph=z%L
            h=np.bincount(ph,minlength=L)
            print(f"     mod {L:5d}: max bin {h.max()} min {h.min()} mean {h.mean():.2f} ratio {h.max()/(h.mean()+1e-9):.2f}")

print("\n=== (2) boundary discontinuity scan on D (candidate segment length L) ===")
def bdstat(x,L):
    n=len(x)//L
    if n<8: return (0.0,0.0,1.0)
    b=x[L:n*L:L]                 # first sample of each segment
    prev=x[L-1:(n-1)*L:L]
    jump=np.abs(b[1:]-prev[:len(b)-1]).astype(np.float64)
    # interior reference: same count, random interior positions
    rng=np.random.default_rng(1234)
    pos=rng.integers(1,len(x)-1,n*4)
    ref=np.abs(x[pos]-x[pos-1]).astype(np.float64)
    return jump.mean()/(ref.mean()+1e-12), jump.mean(), ref.mean()
cands=[]
for L in ([1000,1200,1500,2000,2400,2500,2800,3000,3200,3600,4000,4096,4200,4500,4800,5000,
           5200,5400,5600,6000,6400,6800,7000,7200,7500,7800,8000,8192,8400,9000,9600,10000,
           10500,11000,12000,12800,13000,14000,15000,16000,17000,18000,19200,20000,21000,
           22000,24000,25600,26000,28000,30000,32000,36000,40000,42000,48000,50000,56000,
           60000,64000,72000,80000,84000,96000,100000,120000,150000,192000,240000,384000,
           768000,1152000,1536000,1920000]):
    r,j,ref=bdstat(D,L)
    cands.append((r,L,j,ref))
cands.sort(reverse=True)
print("  top boundary-discontinuity ratios (D):")
for r,L,j,ref in cands[:15]:
    print(f"    L={L:8d} ratio {r:.4f}  jump {j:.1f}  interior {ref:.1f}")

print("\n=== (3) spectral flux periodicity of D (glyph/segment boundaries) ===")
F=D.astype(np.float64)
nf=1024; hop=256
nfr=(len(F)-nf)//hop
Sx=np.empty((nfr,nf//2+1),dtype=np.float32)
win=np.hanning(nf).astype(np.float32)
for i in range(nfr):
    a=i*hop
    Sx[i]=np.abs(np.fft.rfft(F[a:a+nf]*win))
flux=np.sqrt((np.diff(np.log1p(Sx),axis=0)**2).sum(axis=1))
print(f"  frames {nfr} flux mean {flux.mean():.3f} sd {flux.std():.3f} p99 {np.percentile(flux,99):.3f}")
fl=flux-flux.mean()
nfp=1<<int(np.ceil(np.log2(len(fl)*2)))
E=np.abs(np.fft.rfft(fl,nfp))
fe=np.fft.rfftfreq(nfp,1.0/(SR/hop))
sel=(fe>=0.5)&(fe<=40)
idx=np.argsort(E[sel])[::-1][:12]
print("  flux-spectrum top peaks (Hz):", [f"{fe[sel][i]:.3f}({E[sel][i]:.3g})" for i in idx])

print("\n=== (4) even/odd deinterleave of D and S ===")
for tag,x in (("D",D),("S",S)):
    a=x[0::2].astype(np.float64); b=x[1::2].astype(np.float64)
    a-=a.mean(); b-=b.mean()
    c=np.corrcoef(a,b)[0,1]
    print(f"  {tag}: corr(even,odd) {c:+.5f}   rms even {a.std():.1f} odd {b.std():.1f}")

print("\n=== (5) sample-domain transforms: bit-reverse / nibble-swap / byteswap ===")
def bitrev16(a):
    v=np.clip(a,-32768,32767).astype(np.int16).view(np.uint16)
    o=np.zeros_like(v)
    for k in range(16):
        o|=((v>>k)&1)<<(15-k)
    return o.view(np.int16).astype(np.int64)
def nibswap(a):
    v=np.clip(a,-32768,32767).astype(np.int16).view(np.uint16)
    o=((v&0xF)<<12)|((v&0xF0)<<4)|((v>>4)&0xF0)|((v>>12)&0xF)
    return o.view(np.int16).astype(np.int64)
def bswap(a):
    return np.clip(a,-32768,32767).astype(np.int16).byteswap().astype(np.int64)
def zcr(x):
    s=np.signbit(x).astype(np.int8)
    return np.count_nonzero(s[1:]!=s[:-1])
def hfratio(x):
    X=np.abs(np.fft.rfft(x[:1<<20].astype(np.float64)))
    return X[len(X)//2:].sum()/X.sum()
for tag,f in (("bitrev16",bitrev16),("nibswap",nibswap),("byteswap",bswap)):
    y=f(D)
    print(f"  {tag:9s} rms {y.std():10.1f} zcr {zcr(y):8d} hf-ratio {hfratio(y):.4f}  (D orig rms {D.std():.1f} zcr {zcr(D)} hf {hfratio(D):.4f})")
