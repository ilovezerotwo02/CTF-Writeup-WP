import numpy as np

a=np.load('/home/zerotwo/isctf4/vs/audio.npy').astype(np.float32)/32768.0
L=a[:,0]; R=a[:,1]; S=(L+R)/2; D=L-R
sr=48000
nfft=8192
win=np.hanning(nfft).astype(np.float32)
def avg_spec(x, seg=200):
    n=min(seg, len(x)//nfft)
    M=[]
    for i in range(n):
        o=i*(len(x)//max(n,1))
        f=x[o:o+nfft]
        if len(f)<nfft: break
        M.append(np.abs(np.fft.rfft(f*win)))
    return np.array(M).mean(axis=0)
f=np.fft.rfftfreq(nfft,1/sr)
for nm,x in (('L',L),('R',R),('S',S),('D',D)):
    A=avg_spec(x)
    A/=A.max()
    db=20*np.log10(A+1e-12)
    # band averages
    bands=[(0,100),(100,500),(500,1000),(1000,4000),(4000,8000),(8000,12000),(12000,16000),(16000,20000),(20000,24000)]
    print(nm, " ".join("%d-%d:%.1f"%(lo,hi,db[(f>=lo)&(f<hi)].mean()) for lo,hi in bands))
# correlation of log spectra S vs D
AS=avg_spec(S); AD=avg_spec(D)
lg=lambda A: 20*np.log10(A+1e-12)
print("corr logspec S vs D: %.4f"%np.corrcoef(lg(AS),lg(AD))[0,1])
print("high band (16k-24k) D energy rel to total:", float((AD[(f>16000)]**2).sum()/(AD**2).sum()))
print("high band (16k-24k) S energy rel to total:", float((AS[(f>16000)]**2).sum()/(AS**2).sum()))
