import numpy as np
a=np.load('/home/zerotwo/isctf4/vs/audio.npy')
L=a[:,0]; R=a[:,1]
sr=48000
# look at spectrum of a chunk
def peaks(x, nfft=8192, top=12):
    w=np.hanning(nfft)
    S=np.abs(np.fft.rfft(x[:nfft]*w))
    f=np.fft.rfftfreq(nfft,1/sr)
    idx=np.argsort(S)[::-1][:top]
    return sorted([(round(f[i],1), round(float(S[i]),1)) for i in idx])
print("peaks 0.5s in:", peaks(L[sr//2:sr//2+8192]))
print("peaks 5s in:", peaks(L[5*sr:5*sr+8192]))
print("peaks 30s in:", peaks(L[30*sr:30*sr+8192]))
print("peaks 100s in:", peaks(L[100*sr:100*sr+8192]))
# energy in narrow bands over time: check for steady tones
def bandpow(x, f, bw=50, nfft=2048):
    hop=nfft//2
    w=np.hanning(nfft)
    n=(len(x)-nfft)//hop
    idx=np.arange(nfft)[None,:]+hop*np.arange(n)[:,None]
    S=np.abs(np.fft.rfft(x[idx]*w,axis=1))
    freqs=np.fft.rfftfreq(nfft,1/sr)
    sel=(freqs>=f-bw)&(freqs<=f+bw)
    return S[:,sel].mean(axis=1), n
# check DC / low freq content
seg=L[:sr*5]
S=np.abs(np.fft.rfft(seg*np.hanning(len(seg))))
f=np.fft.rfftfreq(len(seg),1/sr)
print("low-freq (0-200Hz) energy ratio:", float(S[f<200].mean()/S.mean()))
print("spectrum centroid:", float((S*f).sum()/S.sum()))
# is it identical structure in R? correlation
print("corr L,R:", float(np.corrcoef(L[:1000000],R[:1000000])[0,1]))
diff=(L-R)
print("diff stats", diff.min(), diff.max(), diff.std())
print("diff first 1000 samples:", diff[:60].astype(int))
print("L first 60:", L[:60].astype(int))
