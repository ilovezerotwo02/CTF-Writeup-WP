#!/usr/bin/env python3
# hf3.py -- block-synchronous carrier detection + symbol decoding
# hypothesis: N=9219456=1152*8003 -> 1152 blocks, 6 blocks/s, one symbol per block
import numpy as np

W='/home/zerotwo/isctf4/vs/'
raw=open(W+'out2.wav','rb').read()
pcm=np.frombuffer(raw[44:],dtype='<i2').reshape(-1,2).astype(np.float64)
L=pcm[:,0];R=pcm[:,1];S=(L+R)/2.0;D=(L-R)/2.0
N=len(S); SR=48000.0
print("N",N,"= 1152*8003 ?",1152*8003==N)

MAGS=[b'ISCTF',b'flag{',b'CTF{',b'ISCTF{',b'PK\x03\x04',b'\x89PNG',b'%PDF',b'BZh9']
HITS=[0]
def scan(tag,b):
    for m in MAGS:
        i=b.find(m)
        if i>=0:
            print(f"  ***HIT {tag} {m} @{i} ctx={b[max(0,i-8):i+60]}")
            HITS[0]+=1
def prn(b): return sum(32<=c<127 for c in b)/max(1,len(b))
def tobytes(bits,msb=True,pol=0):
    out=bytearray()
    for i in range(0,len(bits)-7,8):
        v=0
        for j in range(8):
            bit=int(bits[i+j])^pol
            if msb: v=(v<<1)|bit
            else:   v|=bit<<j
        out.append(v)
    return bytes(out)

def candidates():
    ds=[]
    for n in range(200,4001):
        if N%n==0: ds.append(n)
    return ds

cand=candidates()
print("nb divisors in [200,4000]:",cand)
short=[c for c in cand if abs(c/ (N/48000.0) - round(c/(N/48000.0)))<0.06 or c in (288,384,576,1152)]
print("shortlist:",short)

best=(0,None,None,None)
for nb in cand:
    P=N//nb
    x=S if True else None
    X=x[:nb*P].reshape(nb,P)
    Z=np.fft.rfft(X,axis=1)
    mag=np.abs(Z); ph=Z/np.maximum(mag,1e-12)
    C=np.abs(ph.mean(axis=0))
    # ignore DC and very low bins (<3 bins)
    k=int(np.argmax(C[4:]))+4
    print(f"  nb={nb:6d} P={P:7d} symrate={nb/(N/SR):7.3f}Hz  maxC={C[k]:.4f} @ {k*SR/P:9.2f}Hz(bin{k})")
    if C[k]>best[0]: best=(C[k],nb,k)
print("BEST coherence:",best)
cf,nb,k=best
P=N//nb
print(f"\n=== decode on nb={nb} P={P} bin={k} f={k*SR/P:.3f}Hz ===")

def decode(view,x,tag):
    blk=x[:nb*P].reshape(nb,P)
    t=np.arange(P)/SR
    osc=np.exp(-2j*np.pi*k*t/P)
    Xb=blk@osc
    amp=np.abs(Xb); ang=np.angle(Xb)
    ref=np.mean(Xb/np.maximum(amp,1e-12))
    Xr=Xb*np.conj(ref)/np.maximum(amp,1e-12)
    print(f" [{tag}] amp pct {np.percentile(amp,[1,5,25,50,75,95,99]).round(1)}")
    h,a=np.histogram(ang,bins=16,range=(-np.pi,np.pi))
    print(f" [{tag}] angle hist16 {h}")
    h2,a2=np.histogram(Xr.real,bins=8,range=(-1,1))
    print(f" [{tag}] Re(unit) hist8 {h2}   mean {Xr.real.mean():+.3f} sd {Xr.real.std():.3f}")
    h3,a3=np.histogram(amp,bins=10)
    print(f" [{tag}] amp hist10 {h3}")
    # BPSK variants
    for name,bits in [("Re>0",(Xr.real>0).astype(int)),
                      ("Im>0",(Xr.imag>0).astype(int)),
                      ("amp>med",(amp>np.median(amp)).astype(int)),
                      ("amp>2mean",(amp>np.mean(amp)).astype(int))]:
        for msb in (True,False):
            for pol in (0,1):
                b=tobytes(bits,msb,pol)
                tg=f"{tag}/{name}/{'msb' if msb else 'lsb'}/pol{pol}"
                scan(tg,b)
                p=prn(b[:])
                if p>0.80:
                    print(f"  PRN>0.8 {tg} {p:.3f} :: {b[:80]}")
    # 4-level amplitude -> 2 bits
    q=np.percentile(amp,[25,50,75])
    lv=np.digitize(amp,q)
    for shift in (0,1):
        b=[]
        for v in lv:
            b.append((v>>1)&1); b.append(v&1)
        for msb in (True,False):
            for pol in (0,1):
                bb=tobytes(b,msb,pol)
                scan(f"{tag}/ask4/{'msb' if msb else 'lsb'}/pol{pol}",bb)

decode("S",S,"S")
decode("D",D,"D")
decode("L",L,"L")
print("\nTOTAL HITS",HITS[0])
