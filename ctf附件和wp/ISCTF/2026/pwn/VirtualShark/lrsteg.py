#!/usr/bin/env python3
# lrsteg.py -- untested stereo carriers: inter-channel PHASE quantisation and PAN bits.
# Classic stereo stego: hide bits in the L/R phase difference (must be quantised to a
# small set of values) or in which channel is louder per subband.
import numpy as np, struct
W='/home/zerotwo/isctf4/vs/'
raw=open(W+'out2.wav','rb').read()
pcm=np.frombuffer(raw[44:],dtype='<i2').reshape(-1,2).astype(np.float64)
L=pcm[:,0]; R=pcm[:,1]; N=len(L); SR=48000.0
print("N",N)

# ---------- 1. inter-channel phase difference per STFT bin ----------
for nfft in (1024,2048):
    hop=nfft//2
    nf=(N-nfft)//hop
    win=np.hanning(nfft)
    ph=[]; mag=[]
    for k in range(0,min(nf,4000)):
        a=L[k*hop:k*hop+nfft]*win; b=R[k*hop:k*hop+nfft]*win
        A=np.fft.rfft(a); B=np.fft.rfft(b)
        c=A*np.conj(B)
        m=np.abs(c)
        good=m>np.percentile(m,50)
        ph.append(np.angle(c[good])); mag.append(m[good])
    ph=np.concatenate(ph)
    h,edges=np.histogram(ph,bins=36,range=(-np.pi,np.pi))
    print(f"\nnfft={nfft} inter-channel phase hist (36 bins):")
    print("  ",h.tolist())
    print(f"  mean|cos| {np.abs(np.cos(ph)).mean():.4f} mean|sin| {np.abs(np.sin(ph)).mean():.4f}")
    print(f"  phase std {ph.std():.4f} (uniform random = 1.8138)")
    # 2-level quantisation test: is |angle| near 0 or pi (i.e. sign flip = 1 bit)?
    q=(np.abs(ph)>np.pi/2).astype(int)
    print(f"  frac |phase|>pi/2 : {q.mean():.4f}  (0.5 = no structure)")
    # bits from sign of cos(phase) -> then byte pack, scan
    bits=(np.cos(ph)>0).astype(np.uint8)
    for order_name in ('msb','lsb'):
        for pol in (0,1):
            bb=bits if pol==0 else 1-bits
            n8=len(bb)//8*8
            if order_name=='msb':
                by=bytes(int(''.join(map(str,bb[i:i+8])),2) for i in range(0,n8,8))
            else:
                by=bytes(int(''.join(map(str,bb[i:i+8][::-1])),2) for i in range(0,n8,8))
            pr=sum(1 for c in by[:2048] if 32<=c<127)/2048.0
            hits=[m for m in (b'ISCTF',b'flag{',b'CTF{',b'\x89PNG',b'PK') if by.find(m)>=0]
            if pr>0.70 or hits:
                print(f"    !! phase-bit {order_name} pol{pol}: printable {pr:.3f} hits {hits}")

# ---------- 2. PAN stego: per subband, which channel is louder ----------
print("\n--- PAN (which channel louder) per subband per frame ---")
bands=[(0,200),(200,500),(500,1000),(1000,2000),(2000,4000),(4000,8000),(8000,16000)]
for nfft in (1024,4096):
    hop=nfft//2
    nf=(N-nfft)//hop
    f=np.fft.rfftfreq(nfft,1/SR)
    res=[]
    for lo,hi in bands:
        m=(f>=lo)&(f<hi)
        bits=[]
        for k in range(nf):
            a=np.abs(np.fft.rfft(L[k*hop:k*hop+nfft]))[m]
            b=np.abs(np.fft.rfft(R[k*hop:k*hop+nfft]))[m]
            bits.append(1 if a.sum()>b.sum() else 0)
        bits=np.array(bits,dtype=np.uint8)
        frac=bits.mean()
        # byte pack & scan
        hits=[]
        for order_name in ('msb','lsb'):
            for pol in (0,1):
                bb=bits if pol==0 else 1-bb
                n8=len(bb)//8*8
                if n8<8: continue
                if order_name=='msb':
                    by=bytes(int(''.join(map(str,bb[i:i+8])),2) for i in range(0,n8,8))
                else:
                    by=bytes(int(''.join(map(str,bb[i:i+8][::-1])),2) for i in range(0,n8,8))
                for mm in (b'ISCTF',b'flag{',b'CTF{',b'\x89PNG'):
                    if by.find(mm)>=0: hits.append((mm,order_name,pol))
        res.append((lo,hi,frac,len(bits),hits))
        print(f"  nfft={nfft} band {lo}-{hi}: ones frac {frac:.4f} bits {len(bits)} hits {hits}")
print("\nIf ones-frac ~0.5 everywhere and no hits -> pan stego absent.")

# ---------- 3. global L vs R loudness relation ----------
print("\n--- global channel statistics ---")
print(f"  rms L {np.sqrt((L*L).mean()):.2f}  rms R {np.sqrt((R*R).mean()):.2f}")
print(f"  corr(L,R) {np.corrcoef(L,R)[0,1]:.6f}")
print(f"  frac L>R {(L>R).mean():.4f}  frac L==R {(L==R).mean():.4f}")
print(f"  max |L-R| {np.abs(L-R).max():.0f}  mean |L-R| {np.abs(L-R).mean():.2f}")
print(f"  unique diff values {len(np.unique(L-R))}")
