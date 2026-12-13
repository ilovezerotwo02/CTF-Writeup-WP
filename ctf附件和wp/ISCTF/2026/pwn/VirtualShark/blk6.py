#!/usr/bin/env python3
# blk6.py -- test the "1152 symbols @ 6 baud" hypothesis:
#   per 8000-sample block, measure low-band dominant frequency / 48Hz amplitude / energies,
#   check quantization into a small alphabet; also test 6Hz pulse train in envelopes.
import numpy as np
W='/home/zerotwo/isctf4/vs/'
raw=open(W+'out2.wav','rb').read()
pcm=np.frombuffer(raw[44:],dtype='<i2').reshape(-1,2).astype(np.float64)
L=pcm[:,0];R=pcm[:,1];S=(L+R)/2.0;D=(L-R)/2.0
N=len(S);SR=48000.0
BS=8000
NB=N//BS
print(f"N={N} SR={SR} BS={BS} NB={NB} remainder={N-NB*BS}")

def bp(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1.0/SR)
    m=((f>=lo)&(f<=hi)).astype(float)
    return np.fft.irfft(X*m,n=len(x))

print("\n=== (A) 6 Hz pulse train? FFT of smoothed envelope ===")
for tag,x in (("S",S),("D",D)):
    for lo,hi in ((0,8000),(8100,16000)):
        if hi>24000: hi=24000
        y=bp(x,lo,hi) if lo>0 else x
        a=np.abs(y)
        # smooth envelope with 200-sample box (239.9 Hz cutoff)
        k=200
        env=np.convolve(a,np.ones(k)/k,mode='same')
        env=env-env.mean()
        nf=1<<22
        E=np.abs(np.fft.rfft(env,nf))
        fe=np.fft.rfftfreq(nf,1.0/SR)
        sel=(fe>=0.5)&(fe<=30)
        idx=np.argsort(E[sel])[::-1][:12]
        fs=fe[sel][idx]; es=E[sel][idx]
        print(f"  env {tag} {lo}-{hi}Hz top peaks: "+", ".join(f"{f:.3f}Hz({e:.3g})" for f,e in zip(fs,es)))

print("\n=== (B) per-block low-band (20-120Hz) measurements, 1152 blocks ===")
lo_n=int(20*BS/SR); hi_n=int(120*BS/SR)   # bins within block FFT
feat={}
for tag,x in (("S",S),("D",D),("L",L),("R",R)):
    blk=x[:NB*BS].reshape(NB,BS)
    F=np.fft.rfft(blk,axis=1)
    fr=np.fft.rfftfreq(BS,1.0/SR)
    mag=np.abs(F[:,lo_n:hi_n+1])
    k=mag.argmax(axis=1)
    domf=fr[lo_n:hi_n+1][k]
    doma=mag[np.arange(NB),k]
    # Goertzel-ish amplitude at 48 Hz
    b48=int(round(48.0*BS/SR))
    a48=np.abs(F[:,b48])
    # energy split
    e_low=np.sqrt((np.abs(F[:,:int(200*BS/SR)])**2).sum(axis=1))/BS
    e_mid=np.sqrt((np.abs(F[:,int(200*BS/SR):int(4000*BS/SR)])**2).sum(axis=1))/BS
    e_hf=np.sqrt((np.abs(F[:,int(8000*BS/SR):])**2).sum(axis=1))/BS
    rms=np.sqrt((blk**2).mean(axis=1))
    feat[tag]=dict(domf=domf,doma=doma,a48=a48,e_low=e_low,e_mid=e_mid,e_hf=e_hf,rms=rms)
    print(f"  -- {tag} --")
    print(f"     domf: distinct {len(np.unique(domf))} min {domf.min():.2f} max {domf.max():.2f} mean {domf.mean():.2f} sd {domf.std():.2f}")
    print(f"       top values: {np.unique(domf,return_counts=True)[0][:1]} ... hist10 {np.histogram(domf,bins=10)[0].tolist()}")
    for kk in ('doma','a48','e_low','e_mid','e_hf','rms'):
        v=feat[tag][kk]
        print(f"     {kk:6s} min {v.min():.4g} max {v.max():.4g} mean {v.mean():.4g} sd {v.std():.4g}")

def sep2(v):
    v=np.sort(v); 
    best=0
    for i in range(1,len(v)):
        if i<2 or len(v)-i<2: continue
        a,b=v[:i],v[i:]
        s=(b.mean()-a.mean())/np.sqrt((a.var()+b.var())/2+1e-30)
        best=max(best,abs(s))
    return best
print("\n=== (C) 2-means separation of per-block features (true bimodal >3) ===")
for tag in feat:
    for kk in ('domf','doma','a48','e_low','e_mid','e_hf','rms'):
        print(f"  {tag}.{kk:6s} sep {sep2(feat[tag][kk]):.3f}")

print("\n=== (D) quantization census: are domf / a48 on a grid? ===")
for tag in ('S','D'):
    for kk in ('domf','a48','doma'):
        v=feat[tag][kk]
        q=v/np.median(np.abs(np.diff(np.unique(v)))+1e-30) if len(np.unique(v))>1 else np.zeros(1)
        print(f"  {tag}.{kk:6s} unique {len(np.unique(v))} / {len(v)}  first20 {np.round(v[:20],3).tolist()}")

print("\n=== (E) byte assembly from per-block features (all quantizations) ===")
magics=[b'ISCTF',b'flag{',b'CTF{',b'PK\x03\x04',b'\x89PNG',b'%PDF',b'\x7fELF',b'GIF89a',b'RIFF',b'7z\xbc\xaf',b'BZh9',b'Rar!']
def scan(name,by):
    b=bytes(by)
    hits=[(m,b.find(m)) for m in magics if b.find(m)>=0]
    pr=sum(1 for c in b if 32<=c<127)/max(1,len(b))
    if hits or pr>0.75:
        print(f"  HIT {name} len {len(b)} printable {pr:.3f} hits {hits}")
    return len(hits)
tot=0
for tag in feat:
    for kk in ('domf','a48','doma','e_low','e_mid','e_hf','rms'):
        v=feat[tag][kk]
        for mode in ('rank','median','mean','quarts','lin255'):
            if mode=='rank':
                order=np.argsort(np.argsort(v)); q=(order*256//len(v)).astype(int)
            elif mode=='median': q=(v>np.median(v)).astype(int)
            elif mode=='mean': q=(v>v.mean()).astype(int)
            elif mode=='quarts':
                qs=np.quantile(v,[0.25,0.5,0.75]); q=np.digitize(v,qs)
            else:
                lo,hi=np.percentile(v,[2,98]); q=np.clip(((v-lo)/(hi-lo+1e-30)*256).astype(int),0,255)
            for bits in ((1,) if mode in('median','mean') else (8,) if mode in('rank','lin255') else (2,)):
                if bits==1:
                    for m in (1,8):  # pack 1 bit per symbol
                        arr=q.astype(np.uint8)
                        by=np.packbits(arr) if m==1 else np.packbits(arr,bitorder='little')
                        tot+=scan(f"{tag}.{kk}.{mode}.pack{m}",by)
                        tot+=scan(f"{tag}.{kk}.{mode}.inv.pack{m}",1-arr if False else np.packbits(1-arr,bitorder='big' if m==1 else 'little'))
                else:
                    tot+=scan(f"{tag}.{kk}.{mode}.u8",q.astype(np.uint8))
print(f"  TOTAL HITS {tot}")
