#!/usr/bin/env python3
# bpsk.py -- 6 baud (8000-sample frame) symbol extraction.
# The 6.00 Hz comb is the FFT bin grid of an 8000-sample frame (48000/8000 = 6.00 Hz),
# so the audio is very likely a 1152-frame (6 fps) stream carrying one symbol per frame.
import numpy as np
W='/home/zerotwo/isctf4/vs/'
raw=open(W+'out2.wav','rb').read()
pcm=np.frombuffer(raw[44:],dtype='<i2').reshape(-1,2).astype(np.float64)
L=pcm[:,0];R=pcm[:,1];S=(L+R)/2.0;D=(L-R)/2.0
N=len(S);SR=48000.0

MAGICS=[b'ISCTF',b'ISCTF{',b'flag{',b'CTF{',b'PK\x03\x04',b'\x89PNG',b'%PDF',b'\x7fELF',
        b'GIF89a',b'RIFF',b'7z\xbc\xaf',b'BZh9',b'Rar!',b'http',b'B1ue',b'blue']

def scan(name,bits):
    bits=np.asarray(bits,dtype=np.uint8)
    out=[]
    for order in ('big','little'):
        for inv in (0,1):
            a=(1-bits) if inv else bits
            by=np.packbits(a,bitorder=order).tobytes()
            for m in MAGICS:
                p=by.find(m)
                if p>=0: out.append((name,order,inv,m,p,by[max(0,p-8):p+64]))
            pr=sum(1 for c in by if 32<=c<127)/max(1,len(by))
            if pr>0.80 and len(by)>16:
                out.append((name,order,inv,b'PRINT',0,by[:64]))
    return out

hits=[]
BS=8000
NB=N//BS
print(f"N={N} BS={BS} NB={NB}")

# precompute per-block FFT once per view
views={'L':L,'R':R,'S':S,'D':D,'X':(L-R)}
feats={}
for vn,x in views.items():
    blk=x[:NB*BS].reshape(NB,BS)*np.hanning(BS)
    F=np.fft.rfft(blk,axis=1)
    feats[vn]=F
    print(f"  {vn}: F shape {F.shape}")

carriers=[6*k for k in range(1,41)]+[480,600,1000,1200,2400,4800,7200,9600,10668,12000,14400]
carriers=sorted(set(carriers))
print(f"\ncarriers ({len(carriers)}): {carriers}")

nb_hit=0
for vn,F in feats.items():
    for fc in carriers:
        b=int(round(fc*BS/SR))
        if b<1 or b>=F.shape[1]: continue
        z=F[:,b]                      # complex amplitude at fc for every frame
        re=z.real; im=z.imag; amp=np.abs(z); ph=np.angle(z)
        cands={
            're>0':(re>0).astype(np.uint8),
            'im>0':(im>0).astype(np.uint8),
            'ph>0':(ph>0).astype(np.uint8),
            'amp>med':(amp>np.median(amp)).astype(np.uint8),
            'phdiff':(np.diff(np.unwrap(ph))>0).astype(np.uint8),
            're>mean':(re>re.mean()).astype(np.uint8),
        }
        for cn,bits in cands.items():
            hits+=scan(f"{vn}_fc{fc}_{cn}",bits)
            nb_hit+=1
print(f"\ntested {nb_hit} bitstreams")

print("\n=== HITS ===")
for h in hits:
    print(" ",h)
print(f"total {len(hits)}")
