import numpy as np, math

a=np.load('/home/zerotwo/isctf4/vs/audio.npy').astype(np.int32)
L=a[:,0]; R=a[:,1]
D=(L-R).astype(np.int32)
S=((L+R)>>1).astype(np.int32)

def flatness(x, nfft=8192):
    n=len(x)//nfft
    win=np.hanning(nfft).astype(np.float32)
    fr=x[:n*nfft].reshape(n,nfft).astype(np.float32)*win
    P=np.abs(np.fft.rfft(fr,axis=1))**2
    P=P[:,1:]
    g=np.exp(np.log(P+1e-12).mean(axis=1))
    am=P.mean(axis=1)
    return float((g/am).mean())

def autocorr_peak(x, maxlag=4096):
    x=x[:65536].astype(np.float64)
    x=x-x.mean()
    n=1<<int(np.ceil(np.log2(2*len(x))))
    F=np.fft.rfft(x,n)
    ac=np.fft.irfft(F*np.conj(F),n)[:len(x)]
    ac/=ac[0]
    seg=ac[8:maxlag]
    i=int(np.argmax(seg))+8
    return i, float(ac[i]), float(np.abs(ac[1:maxlag]).max())

def entropy_bits(bits):
    p=bits.mean()
    if p==0 or p==1: return 0.0
    return float(-(p*math.log2(p)+(1-p)*math.log2(1-p)))

print("=== spectral flatness (1=white noise) ===")
for nm,x in (('L',L),('R',R),('S',S),('D',D)):
    print(nm, "flatness %.4f"%flatness(x.astype(np.float32)))

print("=== autocorrelation of D ===")
print(autocorr_peak(D))

print("=== LSB entropy ===")
for nm,x in (('L',L),('R',R),('S',S),('D',D)):
    for bit in (0,1,2):
        b=((x>>bit)&1).astype(np.uint8)
        print(nm,"bit%d entropy=%.5f mean=%.4f"%(bit,entropy_bits(b),b.mean()))

print("=== differential LSB ===")
for nm,f in (('D&1',(D&1)),('absD&1',(np.abs(D)&1)),('L^R&1',((L^R)&1)),
             ('Llsb^Rlsb',((L&1)^(R&1))),('xor all',(L&1)^(R&1)^(D&1))):
    b=f.astype(np.uint8)
    print(nm,"mean=%.4f"%b.mean())

print("=== byte histogram of D low byte ===")
v=(D&0xff).astype(np.uint8)
h=np.bincount(v,minlength=256)
print("chi2 = %.1f (255 df, expect ~255)"%float(((h-h.mean())**2/h.mean()).sum()))
print("top10", np.argsort(h)[::-1][:10], h[np.argsort(h)[::-1][:10]])

print("=== periodic structure: FFT of LSB sequence ===")
b=((D&1).astype(np.float32)-0.5)
n=1<<20
Sf=np.abs(np.fft.rfft(b[:n]))
idx=np.argsort(Sf)[::-1][:10]
print("top freqs (cycles per sample over %d):"%n, idx, np.round(Sf[idx],1))
print("=> periods:", np.round(n/np.maximum(idx,1),2)[:10])
