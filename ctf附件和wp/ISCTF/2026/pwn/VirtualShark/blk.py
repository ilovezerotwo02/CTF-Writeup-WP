#!/usr/bin/env python3
# blk.py -- (1) mirror test 0-8k vs 8-16k  (2) per-8000-sample-block symbol decode
#           (3) pitch / speech check on high-passed band
import numpy as np

W='/home/zerotwo/isctf4/vs/'
raw=open(W+'out2.wav','rb').read()
pcm=np.frombuffer(raw[44:],dtype='<i2').reshape(-1,2).astype(np.float64)
L=pcm[:,0];R=pcm[:,1];S=(L+R)/2.0;D=(L-R)/2.0
N=len(S); SR=48000.0
print("N",N,"  N/8000 =",N/8000.0,"  blocks1152*8003 =",1152*8003)

# ---------------- (1) mirror test ----------------
print("\n=== (1) mirror test: is 8-16kHz an exact mirror of 0-8kHz? ===")
Fs=np.fft.rfft(S); fr=np.fft.rfftfreq(N,1.0/SR)
for name,x in [("S",S),("L",L),("D",D)]:
    X=np.fft.rfft(x)
    idx=np.arange(len(fr))
    f=fr
    # a(f) for f in [100,7900], paired with 16000-f
    lo=100; hi=7900
    m=(f>=lo)&(f<=hi)
    fp=f[m]
    mp=(f>=16000-hi)&(f<=16000-lo)
    fq=f[mp]
    # match bins: fq should equal 16000-fp in reverse order
    A=np.abs(X[m])
    B=np.abs(X[mp])[::-1]
    n=min(len(A),len(B))
    A=A[:n]; B=B[:n]
    # fit scale
    sc=(A*B).sum()/(B*B).sum()+1e-30
    resid=np.abs(A-sc*B)
    print(f" {name}: n={n} scale={sc:.4f} corr={np.corrcoef(A,sc*B)[0,1]:.6f} "
          f"relresid med={np.median(resid/(A+1e-9)):.4f} mean={np.mean(resid/(A+1e-9)):.4f}")
    # per-frequency relative difference in dB, coarse
    print(f"   rel-diff percentiles (%): ",np.percentile(100*resid/(A+1e-9),[50,90,99]).round(2))

# ---------------- (2) per-8000-sample block ----------------
print("\n=== (2) per-8000-sample block features (1152 blocks) ===")
BS=8000
NB=N//BS
print(" blocks",NB,"remainder",N-NB*BS)

def bp(x,lo,hi,sr=SR):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1.0/sr)
    m=(1/(1+np.exp(-(f-lo)/(lo*0.02+0.5))))*(1/(1+np.exp((f-hi)/(hi*0.02+0.5))))
    return np.fft.irfft(X*m,n=len(x))

# analysis band 150-3400 to avoid bass
hb=bp(S,150,3400)
hbd=bp(D,150,3400)

feats={}
for nm,x in [("S",S),("D",D),("Sh",hb),("Dh",hbd),("L",L),("R",R)]:
    v=x[:NB*BS].reshape(NB,BS)
    feats[nm+"_rms"]=np.sqrt((v**2).mean(axis=1))
    feats[nm+"_mean"]=v.mean(axis=1)
    feats[nm+"_zero"]=(v==0).sum(axis=1)
    feats[nm+"_lsb"]=np.abs(v).astype(np.int64)&1
    feats[nm+"_lsb"]=feats[nm+"_lsb"].mean(axis=1)
    # spectral centroid
    Z=np.abs(np.fft.rfft(v*np.hanning(BS),axis=1))
    ff=np.fft.rfftfreq(BS,1.0/SR)
    feats[nm+"_cen"]=(Z*ff).sum(axis=1)/(Z.sum(axis=1)+1e-9)
    # energy in sub-bands
    for lo,hi in [(150,500),(500,1000),(1000,2000),(2000,3400),(4000,8000)]:
        mm=(ff>=lo)&(ff<hi)
        feats[nm+f"_e{lo}"]=((Z[:,mm]**2).sum(axis=1))

MAGS=[b'ISCTF',b'flag{',b'CTF{',b'PK\x03\x04',b'\x89PNG',b'%PDF',b'BZh9',b'\x1f\x8b']
HITS=[0]
def scan(tag,b):
    for m in MAGS:
        i=b.find(m)
        if i>=0:
            print(f"  ***HIT {tag} {m} @{i} {b[max(0,i-6):i+56]}")
            HITS[0]+=1
def tobytes(bits,msb=True,pol=0):
    out=bytearray()
    for i in range(0,len(bits)-7,8):
        v=0
        for j in range(8):
            bit=int(bits[i+j])^pol
            if msb: v=(v<<1)|bit
            else: v|=bit<<j
        out.append(v)
    return bytes(out)

def sep1(v):
    mn,mx=v.min(),v.max(); c1,c2=mn,mx
    for _ in range(100):
        a1=a2=n1=n2=0
        for t in v:
            if abs(t-c1)<abs(t-c2): a1+=t;n1+=1
            else: a2+=t;n2+=1
        if n1<3 or n2<3: break
        c1,c2=a1/n1,a2/n2
    v1=v[np.abs(v-c1)<np.abs(v-c2)]; v2=v[np.abs(v-c1)>=np.abs(v-c2)]
    if len(v1)<2 or len(v2)<2: return 0
    return abs(c1-c2)/(np.sqrt((v1.var()+v2.var())/2)+1e-12)

print(" feature summary + 2means sep:")
order=sorted(feats.items(), key=lambda kv:-sep1(kv[1]))
for k,v in order[:25]:
    print(f"   {k:14s} min {v.min():12.4f} max {v.max():12.4f} sep {sep1(v):6.3f}")

print("\n bit assembly for all features (median threshold) x msb/lsb x pol:")
for k,v in feats.items():
    med=np.median(v)
    for thr_name,thr in [("med",med),("mean",v.mean())]:
        bits=(v>thr).astype(int)
        for msb in (True,False):
            for pol in (0,1):
                b=tobytes(bits,msb,pol)
                scan(f"{k}/{thr_name}/{'msb' if msb else 'lsb'}/p{pol}",b)
print(" TOTAL HITS",HITS[0])

# also: bitplane images of 1152-block feature matrix? skip.

# ---------------- (3) pitch on high-passed band ----------------
print("\n=== (3) pitch / speech check on 150-3400Hz band ===")
for t in [5,30,60,100,150]:
    a=int(t*SR); seg=hb[a:a+SR]           # 1 s
    seg=seg-seg.mean()
    n=len(seg); nf=1<<(2*n-1).bit_length()
    X=np.fft.rfft(seg,nf); ac=np.fft.irfft(X*np.conj(X),nf)[:600]
    ac=ac/ac[0]
    lo,hi=60,400
    k=np.argmax(ac[int(SR/lo):int(SR/hi)])+int(SR/lo)
    print(f"  t={t:3d}s F0={SR/k:7.2f}Hz ac={ac[k]:.4f}  |  ac[lag for 80Hz]={ac[int(SR/80)]:.3f} ac[150Hz]={ac[int(SR/150)]:.3f}")
# syllabic modulation 2-8Hz of the 150-3400 envelope
env=np.sqrt((hb**2))
DEC=480
e=env[:len(env)//DEC*DEC].reshape(-1,DEC).mean(axis=1)
e=e-e.mean()
E=np.abs(np.fft.rfft(e*np.hanning(len(e))))
fe=np.fft.rfftfreq(len(e),DEC/SR)
mm=(fe>=0.5)&(fe<=20)
i=np.argsort(E[mm])[-8:][::-1]
print("  150-3400Hz envelope modulation peaks (0.5-20Hz):")
for k2 in i: print(f"    {fe[mm][k2]:6.3f} Hz amp {E[mm][k2]:.1f}")
