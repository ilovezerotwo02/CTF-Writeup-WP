#!/usr/bin/env python3
# manifold.py -- is the 6-fps (8000-sample-frame) stream a SYMBOL stream?
# Tests: (a) lag-8000 correlation, (b) block spectral similarity / repetition,
#        (c) SVD dimensionality of per-block log-spectra, (d) k-means cluster count.
import numpy as np
W='/home/zerotwo/isctf4/vs/'
raw=open(W+'out2.wav','rb').read()
pcm=np.frombuffer(raw[44:],dtype='<i2').reshape(-1,2).astype(np.float64)
L=pcm[:,0];R=pcm[:,1];S=(L+R)/2.0;D=(L-R)/2.0
N=len(S);SR=48000.0
BS=8000;NB=N//BS
print(f"N={N} BS={BS} NB={NB} rem={N-NB*BS}")

print("\n=== (a) autocorrelation at multiples of 8000 ===")
for tag,x in (('S',S),('D',D),('L',L)):
    x=x-x.mean()
    den=(x*x).sum()
    for lag in (8,16,95,100,1000,4000,8000,16000,24000,24009,64000,80000,96000,192000):
        if lag>=len(x): continue
        c=(x[:-lag]*x[lag:]).sum()/den
        print(f"  {tag} lag {lag:7d} corr {c:+.5f}")

print("\n=== (b) block-to-block similarity (are frames repeated?) ===")
for tag,x in (('S',S),('D',D)):
    blk=x[:NB*BS].reshape(NB,BS)
    blk=blk-blk.mean(axis=1,keepdims=True)
    nrm=np.sqrt((blk*blk).sum(axis=1))
    # normalized dot product matrix in chunks
    best=[]
    step=1152
    C=(blk/nrm[:,None])@(blk/nrm[:,None]).T
    np.fill_diagonal(C,-9)
    off=C.max(axis=1)
    print(f"  {tag}: best match per block: mean {off.mean():+.4f} p50 {np.median(off):+.4f} p99 {np.percentile(off,99):+.4f} max {off.max():+.4f}")
    print(f"      argmax partner of first 12 blocks: {C[:12].argmax(axis=1).tolist()} vals {np.round(C[:12].max(axis=1),4).tolist()}")
    # global: how many pairs > 0.9
    print(f"      pairs corr>0.9: {(C>0.9).sum()//2}   >0.8: {(C>0.8).sum()//2}   >0.7: {(C>0.7).sum()//2}  (of {NB*(NB-1)//2})")

print("\n=== (c) SVD of per-block log-magnitude spectra ===")
for tag,x in (('S',S),('D',D),('L',L)):
    blk=x[:NB*BS].reshape(NB,BS)*np.hanning(BS)
    Mg=np.log1p(np.abs(np.fft.rfft(blk,axis=1)))
    Xm=Mg-Mg.mean(axis=0,keepdims=True)
    # limit to 0-8kHz (bins 0..1333)
    Xm=Xm[:,:1334]
    U,s,Vt=np.linalg.svd(Xm,full_matrices=False)
    ev=s**2/ (s**2).sum()
    print(f"  {tag}: top10 explained var {np.round(ev[:10],4).tolist()}  cum {np.round(np.cumsum(ev[:10]),4).tolist()}")
    print(f"      participation: #components for 90% = {int(np.searchsorted(np.cumsum(ev),0.90)+1)}, for 99% = {int(np.searchsorted(np.cumsum(ev),0.99)+1)}")
    # projection onto first 3 comps: are they quantized?
    for k in range(3):
        p=U[:,k]*s[k]
        print(f"      comp{k}: min {p.min():.3f} max {p.max():.3f} sd {p.std():.3f}  hist8 {np.histogram(p,bins=8)[0].tolist()}")

print("\n=== (d) 1-means vs 2,3,4,8-means on first 4 SVD comps (silhouette-ish) ===")
def kmeans(X,K,iters=80,seed=0):
    rng=np.random.default_rng(seed)
    C=X[rng.choice(len(X),K,replace=False)]
    for _ in range(iters):
        d=((X[:,None,:]-C[None,:,:])**2).sum(axis=2)
        lab=d.argmin(axis=1)
        for k in range(K):
            if (lab==k).any(): C[k]=X[lab==k].mean(axis=0)
    d=((X[:,None,:]-C[None,:,:])**2).sum(axis=2)
    return lab,d.min(axis=1).sum()
for tag in ('S','D'):
    x={'S':S,'D':D}[tag]
    blk=x[:NB*BS].reshape(NB,BS)*np.hanning(BS)
    Mg=np.log1p(np.abs(np.fft.rfft(blk,axis=1)))[:,:1334]
    Xm=Mg-Mg.mean(axis=0,keepdims=True)
    U,s,Vt=np.linalg.svd(Xm,full_matrices=False)
    Z=U[:,:4]*s[:4]
    Z=Z/Z.std(axis=0)
    print(f"  {tag}:")
    prev=None
    for K in (1,2,3,4,5,6,8,12,16):
        if K==1:
            mu=Z.mean(axis=0); inert=((Z-mu)**2).sum()
            print(f"    K={K:2d} inertia {inert:.1f}")
            prev=inert; continue
        best=None
        for sd in range(4):
            lab,inert=kmeans(Z,K,seed=sd)
            if best is None or inert<best[1]: best=(lab,inert)
        print(f"    K={K:2d} inertia {best[1]:.1f}  ratio vs K-1 {best[1]/prev:.4f}  sizes {np.bincount(best[0]).tolist()}")
        prev=best[1]
