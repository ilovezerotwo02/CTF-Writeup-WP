import numpy as np, struct, wave, sys

VS='/home/zerotwo/isctf4/vs/'
b=open(VS+'out.wav','rb').read()
i=12; data=None
while i+8<=len(b):
    cid=b[i:i+4]; sz=struct.unpack('<I',b[i+4:i+8])[0]
    if cid==b'data': data=b[i+8:i+8+sz]; break
    i+=8+sz+(sz&1)
pcm=np.frombuffer(data,dtype='<i2').reshape(-1,2)
L=pcm[:,0].astype(np.int32); R=pcm[:,1].astype(np.int32)
S=((L+R)>>1).astype(np.int32); D=((L-R)>>1).astype(np.int32)
sr=48000

print("=== 1. search literal seed bytes 0x51A7C3D1 ===")
pats={
 'LE 51A7C3D1': bytes.fromhex('d1c3a751'),
 'BE 51A7C3D1': bytes.fromhex('51a7c3d1'),
 'ascii 51A7C3D1': b'51A7C3D1',
 'hexstr lower': b'51a7c3d1',
}
targets={'wav':b, 'pcap':open(VS+'chal.pcapng','rb').read()}
for tn,tb in targets.items():
    print(" file %s len=%d"%(tn,len(tb)))
    for pn,p in pats.items():
        pos=[]; st=0
        while True:
            k=tb.find(p,st)
            if k<0: break
            pos.append(k); st=k+1
            if len(pos)>5: break
        print("   %-16s count>=%d at %s"%(pn,len(pos),pos[:6]))
del targets

print("\n=== 2. export 16k mono wavs for external ASR ===")
def save(name, x, gain=1.0, target=16000):
    y=np.clip(x.astype(np.float64)*gain, -32768, 32767).astype(np.int16)
    # resample by decimation with box filter (48000 -> 16000 = /3)
    k=sr//target
    n=len(y)//k*k
    y=y[:n].reshape(-1,k).mean(axis=1).astype(np.int16)
    with wave.open(VS+name,'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(target)
        w.writeframes(y.tobytes())
    print("  %s  %d samples @16k  (%.1fs)"%(name,len(y),len(y)/target))

save('ex_S.wav', S)
save('ex_D_x4.wav', D, 4.0)     # boost the side channel
save('ex_D_x8.wav', D, 8.0)
save('ex_L.wav', L)

print("\n=== 3. block-boundary (click) detector ===")
def click_test(x, name):
    x=x.astype(np.float64)
    d=np.abs(np.diff(x))
    g=d.mean()
    res=[]
    for B in [128,256,512,1024,2048,4096,8192,16384,24000,32000,48000,65536,96000]:
        idx=np.arange(len(d))%B
        m0=d[idx==0].mean(); m1=d[idx==1].mean()
        res.append((B, m0/g, m1/g))
    print("  %s  (global mean |diff| = %.1f)"%(name,g))
    for B,r0,r1 in res:
        flag=' <== SPIKE' if max(r0,r1)>1.8 else ''
        print("     B=%-7d ratio@0=%.3f ratio@1=%.3f%s"%(B,r0,r1,flag))
for nm,ch in [('L',L),('S',S),('D',D)]:
    click_test(ch[:2000000], nm)

print("\n=== 4. is D speech? pitch (harmonic product spectrum) ===")
def pitch(x, name, t0, dur=2.0):
    seg=x[int(t0*sr):int((t0+dur)*sr)].astype(np.float64)
    nfft=8192; hop=2048
    f0s=[]
    win=np.hanning(nfft)
    for k in range(0,len(seg)-nfft,hop):
        sp=np.abs(np.fft.rfft(seg[k:k+nfft]*win))
        f=np.fft.rfftfreq(nfft,1/sr)
        # HPS with 4 harmonics
        hps=sp.copy()
        for h in (2,3,4):
            dec=sp[::h]
            hps[:len(dec)]*=dec
        m=(f>=70)&(f<=400)
        if hps[m].max()<=0: continue
        f0s.append(f[m][hps[m].argmax()])
    f0s=np.array(f0s)
    if len(f0s)==0: print("  %s: no frames"%name); return
    print("  %-14s t=%.0f-%.0fs  F0 median=%.1f Hz  iqr=%.1f  n=%d  vals=%s"%(
        name,t0,t0+dur,np.median(f0s),np.percentile(f0s,75)-np.percentile(f0s,25),len(f0s),
        np.round(f0s[:14],0).astype(int).tolist()))
for t0 in (5,30,60,100,150):
    pitch(S,'S',t0)
    pitch(D,'D',t0)

print("\n=== 5. spectral peak near 6kHz in D (lag-8 periodicity) ===")
nfft=1<<16
seg=D[10*sr:10*sr+nfft].astype(np.float64)*np.hanning(nfft)
sp=np.abs(np.fft.rfft(seg)); f=np.fft.rfftfreq(nfft,1/sr)
top=np.argsort(sp)[::-1][:12]
print("  top bins (freq, mag):", [(round(float(f[t]),1), round(float(sp[t]/sp.max()),3)) for t in sorted(top)])
for lo,hi in [(5900,6100),(11900,12100),(17900,18100)]:
    m=(f>=lo)&(f<=hi)
    print("  band %d-%d Hz: peak rel %.3f at %.1f Hz"%(lo,hi,sp[m].max()/sp.max(),f[m][sp[m].argmax()]))
