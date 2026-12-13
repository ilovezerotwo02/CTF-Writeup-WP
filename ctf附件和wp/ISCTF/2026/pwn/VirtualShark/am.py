#!/usr/bin/env python3
# am.py -- AM demodulation of the 48Hz carrier (6 Hz bit rate = 8000 samples/symbol)
import numpy as np

W='/home/zerotwo/isctf4/vs/'
raw=open(W+'out2.wav','rb').read()
pcm=np.frombuffer(raw[44:],dtype='<i2').reshape(-1,2).astype(np.float64)
L=pcm[:,0];R=pcm[:,1];S=(L+R)/2.0;D=(L-R)/2.0
N=len(S);SR=48000.0
BS=8000
NB=N//BS
print("N",N,"BS",BS,"NB",NB,"remainder",N-NB*BS)

def bp(x,lo,hi,sr=SR,order=4):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1.0/sr)
    m=(1/(1+np.exp(-(f-lo)/(max(lo,1)*0.03+0.3))))*(1/(1+np.exp((f-hi)/(max(hi,1)*0.03+0.3))))
    return np.fft.irfft(X*m,n=len(x))

def hilbert_env(x):
    n=len(x)
    X=np.fft.fft(x)
    h=np.zeros(n)
    if n%2==0:
        h[0]=1; h[1:n//2]=2; h[n//2]=1
    else:
        h[0]=1; h[1:(n+1)//2]=2
    return np.abs(np.fft.ifft(X*h))

print("\n=== carrier hunt: which harmonic has the strongest 6Hz sideband structure? ===")
# For each candidate carrier (multiples of 6), measure modulation depth at 6 Hz:
# take band [f-6, f+6], hilbert envelope, then measure its 6Hz component power / dc
for fc in [24,42,48,54,72,96,144,192,240,288,336,384,480,576,672,768,960,1152,1440,1920]:
    band=bp(S,fc-5,fc+5)
    env=hilbert_env(band)
    e=env[:NB*BS].reshape(NB,BS).mean(axis=1)
    dc=e.mean()
    ac=e.std()
    print(f"  fc={fc:5d}Hz  env mean {dc:12.2f}  sd {ac:10.2f}  moddepth {ac/(dc+1e-9):.4f}")

print("\n=== per-block amplitude of 48Hz carrier (1152 symbols) ===")
band=bp(S,43,53)
env=hilbert_env(band)
e48=env[:NB*BS].reshape(NB,BS).mean(axis=1)
print("  min",e48.min(),"max",e48.max(),"mean",e48.mean(),"sd",e48.std())
print("  first 40:",np.round(e48[:40],1).astype(int).tolist())
# histogram -> bimodal?
h,edges=np.histogram(e48,bins=20)
print("  hist20:",h.tolist())
print("  2-means:")
v=e48.copy(); c1,c2=v.min(),v.max()
for _ in range(200):
    a=np.abs(v-c1)<np.abs(v-c2)
    if a.sum()<3 or (~a).sum()<3: break
    c1,c2=v[a].mean(),v[~a].mean()
print(f"   c1={c1:.2f} n1={a.sum()}  c2={c2:.2f} n2={(~a).sum()}  sep={abs(c1-c2)/np.sqrt((v[a].var()+v[~a].var())/2):.3f}")

MAGS=[b'ISCTF',b'flag{',b'CTF{',b'PK\x03\x04',b'\x89PNG',b'%PDF',b'BZh9',b'\x1f\x8b',b'GIF89a']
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

print("\n=== decode from 48Hz envelope ===")
for name,val in [("e48",e48)]:
    for thr_name,thr in [("med",np.median(val)),("mean",val.mean()),("mid",(val.min()+val.max())/2)]:
        bits=(val>thr).astype(int)
        print(f"  [{name}/{thr_name}] ones {bits.sum()}/{len(bits)} = {bits.mean():.3f}")
        for msb in (True,False):
            for pol in (0,1):
                b=tobytes(bits,msb,pol)
                tg=f"{name}/{thr_name}/{'msb' if msb else 'lsb'}/p{pol}"
                scan(tg,b)
                p=sum(32<=c<127 for c in b)/len(b)
                if p>0.85: print(f"   PRN {p:.3f} {tg} :: {b[:90]}")

# also 4-level (2 bits per symbol) and phase
print("\n=== 4-level from e48 ===")
q=np.percentile(e48,[25,50,75])
lv=np.digitize(e48,q)
print("  level counts",np.bincount(lv,minlength=4).tolist())
for order_name,bits in [("msb2",[b for vv in lv for b in ((vv>>1)&1,vv&1)]),
                        ("lsb2",[b for vv in lv for b in (vv&1,(vv>>1)&1)])]:
    for msb in (True,False):
        for pol in (0,1):
            b=tobytes(bits,msb,pol)
            scan(f"e48/{order_name}/{'msb' if msb else 'lsb'}/p{pol}",b)
            p=sum(32<=c<127 for c in b)/len(b)
            if p>0.85: print(f"   PRN {p:.3f} e48/{order_name} :: {b[:90]}")

# phase of 48Hz per block
print("\n=== phase of 48Hz carrier per block ===")
Xb=np.fft.rfft(band[:NB*BS].reshape(NB,BS),axis=1)
k48=int(round(48*BS/SR))
print("  bin k48 =",k48,"freq",k48*SR/BS)
ph=np.angle(Xb[:,k48])
h,_=np.histogram(ph,bins=12,range=(-np.pi,np.pi))
print("  phase hist12:",h.tolist())
for name,bits in [("re>0",(np.cos(ph)>0).astype(int)),("im>0",(np.sin(ph)>0).astype(int))]:
    for msb in (True,False):
        for pol in (0,1):
            b=tobytes(bits,msb,pol)
            scan(f"ph48/{name}/{'msb' if msb else 'lsb'}/p{pol}",b)
print("\nTOTAL HITS",HITS[0])

# ---- is the file periodic with period 8000? residual after removing mean block waveform ----
print("\n=== periodicity test: subtract mean block waveform (BS=8000) ===")
v=S[:NB*BS].reshape(NB,BS)
meanblk=v.mean(axis=0)
res=v-meanblk
print(f"  total rms {v.std():.2f}   residual rms {res.std():.2f}   explained {100*(1-res.std()**2/v.std()**2):.2f}%")
# also for D
vd=D[:NB*BS].reshape(NB,BS); mb=vd.mean(axis=0); rs=vd-mb
print(f"  D: total rms {vd.std():.2f} residual {rs.std():.2f} explained {100*(1-rs.std()**2/vd.std()**2):.2f}%")
