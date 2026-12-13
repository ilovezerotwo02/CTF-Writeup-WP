#!/usr/bin/env python3
# speed2.py -- CORRECTED slowed-audio test.
# Decimate by factor f (ideal anti-alias LP) and then treat the result as if it were
# played at 48000 Hz. This speeds playback up by f, raising every frequency by f
# (pitch and formants), and shortens duration by f.
# Speech-likeness metrics (no ASR needed):
#   pitchConf : median of max normalised autocorr in 60..400 Hz  (>0.45 good voicing)
#   pitchStab : IQR/median of f0 (low = stable talker)
#   syll      : peak/mean of envelope modulation spectrum in 2..8 Hz (syllable rate)
#   f1        : fraction of energy in 100..3400 Hz (telephone band)
import numpy as np
W='/home/zerotwo/isctf4/vs/'
raw=open(W+'out2.wav','rb').read()
pcm=np.frombuffer(raw[44:],dtype='<i2').reshape(-1,2).astype(np.float64)
L=pcm[:,0];R=pcm[:,1];S=(L+R)/2.0;D=(L-R)/2.0
SR=48000.0

def dec(x,f):
    n=len(x); no=int(n/f)
    if no<1024: return np.zeros(0)
    X=np.fft.rfft(x); keep=no//2+1
    Y=np.zeros(keep,dtype=complex); k=min(keep,len(X)); Y[:k]=X[:k]
    return np.fft.irfft(Y,n=no)*(no/n)

def metrics(x,sr=48000.0,nwin=48,win=0.08):
    if len(x)<int(win*sr)*4: return None
    w=int(win*sr)
    ac_pk=[]; f0=[]
    starts=np.linspace(0,len(x)-w-1,nwin).astype(int)
    for a in starts:
        seg=x[a:a+w]; seg=seg-seg.mean()
        if np.sqrt((seg*seg).mean())<1e-9: continue
        nf=1<<(2*w-1).bit_length()
        X=np.fft.rfft(seg,nf); ac=np.fft.irfft(X*np.conj(X),nf)
        if ac[0]<=0: continue
        ac=ac/ac[0]
        i0=int(sr/400); i1=min(len(ac)-1,int(sr/60))
        if i1<=i0+1: continue
        k=int(np.argmax(ac[i0:i1]))+i0
        ac_pk.append(ac[k]); f0.append(sr/k)
    if not ac_pk: return None
    ac_pk=np.array(ac_pk); f0=np.array(f0)
    # envelope modulation
    env=np.abs(x)
    k2=max(2,int(sr/1000))
    c=np.cumsum(np.insert(env,0,0.0)); sm=(c[k2:]-c[:-k2])/k2
    if len(sm)<256: return None
    E=np.abs(np.fft.rfft(sm-sm.mean()))
    fe=np.fft.rfftfreq(len(sm),1.0/sr)
    m=(fe>=2)&(fe<=8)
    syll=float(E[m].max()/(E[m].mean()+1e-30)) if m.any() else 0.0
    # bands
    X=np.abs(np.fft.rfft(x))**2; fr=np.fft.rfftfreq(len(x),1.0/sr); tot=X.sum()+1e-30
    f1=100*X[(fr>=100)&(fr<3400)].sum()/tot
    f0b=100*X[fr<100].sum()/tot
    return dict(ac=float(np.median(ac_pk)), f0=float(np.median(f0)),
                stab=float((np.percentile(f0,75)-np.percentile(f0,25))/max(1e-9,np.median(f0))),
                syll=syll, t3400=f1, t100=f0b, dur=len(x)/sr)

print("SPEED-UP test: decimate by f, then play at 48 kHz  (frequency x f)")
print("f    dur(s)  bandlim  ac    f0(Hz)  stab  syll  %<100Hz  %100-3400   verdict")
print("-"*100)
res=[]
for f in (1,1.5,2,2.4,3,3.2,3.6,4,4.0,4.8,5,5.33,6,6.4,7,8,9,10,12,16,20,24,32,40,48,60):
    y=dec(S,f) if f>1 else S
    m=metrics(y)
    if m is None: 
        print(f"{f:<5} too short"); continue
    v=[]
    if m['ac']>0.5: v.append("voiced")
    if m['stab']<0.35: v.append("stableF0")
    if m['syll']>4: v.append("syllabic")
    if m['t3400']>55: v.append("phoneband")
    print(f"{f:<5} {m['dur']:7.2f}  {24000/f:7.0f}  {m['ac']:.3f} {m['f0']:7.1f} {m['stab']:5.2f} {m['syll']:5.2f} {m['t100']:7.2f} {m['t3400']:8.2f}   {','.join(v) if v else '-'}")
    res.append((m['ac'],f,m,v))
print("\nTOP by voicing:")
for ac,f,m,v in sorted(res,reverse=True)[:6]:
    print(f"  f={f} ac={m['ac']:.3f} f0={m['f0']:.1f} stab={m['stab']:.2f} syll={m['syll']:.2f} tel={m['t3400']:.1f} dur={m['dur']:.1f}s  {v}")
print("\nSame for D (side):")
for f in (3,4,4.8,6):
    m=metrics(dec(D,f))
    if m: print(f"  D f={f} ac={m['ac']:.3f} f0={m['f0']:.1f} stab={m['stab']:.2f} syll={m['syll']:.2f} tel={m['t3400']:.1f}")

# write the most speech-like candidates as 48k wav for external listening
import struct
def wr(path,x):
    x=np.clip(x,-32768,32767).astype('<i2').tobytes()
    h=b'RIFF'+struct.pack('<I',36+len(x))+b'WAVEfmt '+struct.pack('<IHHIIHH',16,1,1,48000,96000,2,16)+b'data'+struct.pack('<I',len(x))
    open(path,'wb').write(h+x)
for f in (4,4.8,6):
    wr(W+f'sp_{f}x.wav',dec(S,f))
    wr(W+f'sp_{f}x_hp.wav',  dec(S,f)[::1]-0)
print("\nwrote sp_4x/4.8x/6x.wav (S decimated, played at 48k)")
