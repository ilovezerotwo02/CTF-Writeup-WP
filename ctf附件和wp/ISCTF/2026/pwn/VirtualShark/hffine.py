#!/usr/bin/env python3
# hffine.py -- treat 7-16.5kHz as a possible data channel (FSK / OOK / Morse).
# Source appears to be 32kHz material resampled to 48k (cutoff 16.5k), so the HF
# band is real content, not filter residue.
import numpy as np
W='/home/zerotwo/isctf4/vs/'
raw=open(W+'out2.wav','rb').read()
pcm=np.frombuffer(raw[44:],dtype='<i2').reshape(-1,2).astype(np.float64)
L=pcm[:,0]; R=pcm[:,1]; S=(L+R)/2.0; D=(L-R)/2.0
N=len(S); SR=48000.0
print("N",N)

def stft(x,nfft,hop):
    nf=(len(x)-nfft)//hop+1
    idx=np.arange(nfft)[None,:]+hop*np.arange(nf)[:,None]
    fr=x[idx]*np.hanning(nfft)[None,:]
    return np.fft.rfft(fr,axis=1)

# ---------- 1. dominant HF frequency trajectory ----------
for name,x in (('S',S),('D',D),('L',L),('R',R)):
    nfft=256; hop=64
    F=stft(x,nfft,hop)
    f=np.fft.rfftfreq(nfft,1/SR)
    band=(f>=7000)&(f<=16500)
    M=np.abs(F[:,band])
    fb=f[band]
    dom=fb[M.argmax(axis=1)]
    pk=M.max(axis=1)
    thr=np.percentile(pk,90)
    act=pk>thr
    d=dom[act]
    u,c=np.unique(np.round(d),return_counts=True)
    o=np.argsort(-c)
    print(f"\n[{name}] nfft={nfft} hop={hop} frames {M.shape[0]} active(pk>p90) {act.sum()}")
    print(f"  dominant freq: {len(u)} distinct; top12 (freq:count) "+
          ", ".join(f"{u[i]:.0f}:{c[i]}" for i in o[:12]))
    print(f"  frac of active frames whose dom is within 100Hz of a 500Hz grid: "
          f"{np.mean(np.abs(((d+250)%500)-250)<100):.4f}")
    print(f"  pk percentiles p50 {np.percentile(pk,50):.1f} p90 {thr:.1f} p99 {np.percentile(pk,99):.1f}")

# ---------- 2. burst / gap durations in ms (HF envelope, 1ms) ----------
def env_ms(x,lo=7000,hi=16500,ms=1.0):
    nfft=256; hop=64
    F=stft(x,nfft,hop)
    f=np.fft.rfftfreq(nfft,1/SR)
    band=(f>=lo)&(f<=hi)
    e=np.abs(F[:,band]).sum(axis=1)
    # frame period
    per=hop/SR*1000.0
    return e,per

for name,x in (('S',S),('D',D)):
    e,per=env_ms(x)
    for pctl in (85,90,95):
        thr=np.percentile(e,pctl)
        b=(e>thr).astype(np.int8)
        # run lengths
        ch=np.flatnonzero(np.diff(b)!=0)+1
        segs=np.split(b,ch)
        dur=[(len(s)*per, int(s[0])) for s in segs]
        ons=[d for d,v in dur if v==1]; offs=[d for d,v in dur if v==0]
        def stats(a):
            a=np.array(a)
            if len(a)==0: return "none"
            return (f"n{len(a)} p10 {np.percentile(a,10):.1f} p25 {np.percentile(a,25):.1f} "
                    f"p50 {np.median(a):.1f} p75 {np.percentile(a,75):.1f} "
                    f"p90 {np.percentile(a,90):.1f} max {a.max():.1f} mean {a.mean():.2f}")
        print(f"\n[{name}] HF env p{pctl}  frame {per:.2f}ms")
        print(f"  ON  ms: {stats(ons)}")
        print(f"  OFF ms: {stats(offs)}")
        # morse ratio test: cluster ON durations into 2 groups
        if len(ons)>=20:
            a=np.array(ons); a=a[a<400]
            if len(a)>=20:
                best=None
                for t in np.linspace(np.percentile(a,5),np.percentile(a,95),60):
                    g1=a[a<=t]; g2=a[a>t]
                    if len(g1)<5 or len(g2)<5: continue
                    sc=len(g1)*len(g2)*(g2.mean()-g1.mean())**2
                    if best is None or sc>best[0]: best=(sc,t,g1.mean(),len(g1),g2.mean(),len(g2))
                if best:
                    print(f"  2-group ON split t={best[1]:.1f}ms  g1 mean {best[2]:.1f} n{best[3]}"
                          f"  g2 mean {best[4]:.1f} n{best[5]}  ratio {best[4]/max(best[2],1e-9):.2f}")
                    b2=best
                    # build morse string: ON<->dot/dash, OFF<->gap classes
                    ao=np.array(offs); ao=ao[ao<800]
                    # thresholds
                    tdot=best[1]
                    # gap thresholds from kmeans 2 on offs
                    print(f"  OFF percentiles for morse: {np.percentile(ao,[10,25,50,75,90]).round(1).tolist()}")
