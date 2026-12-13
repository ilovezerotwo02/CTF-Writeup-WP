import numpy as np, zlib, struct

a=np.load('/home/zerotwo/isctf4/vs/audio.npy').astype(np.float32)
L=a[:,0]; R=a[:,1]
S=(L+R)/2.0; D=(L-R)/2.0
sr=48000
print("rms L %.4f R %.4f S %.4f D %.4f"%(L.std(),R.std(),S.std(),D.std()))

# cross correlation L vs R (FFT based)
x=L[:1<<20].astype(np.float64); y=R[:1<<20].astype(np.float64)
x=x-x.mean(); y=y-y.mean()
n=1<<21
X=np.fft.rfft(x,n); Y=np.fft.rfft(y,n)
cc=np.fft.irfft(X*np.conj(Y),n)
cc=np.concatenate([cc[-(256):],cc[:257]])
lags=np.arange(-256,257)
k=np.argsort(cc)[::-1][:6]
print("\nL,R xcorr top lags:", [(int(lags[i]), float(cc[i]/cc.max())) for i in k])
print("max |xcorr| at 0:", float(cc[256]/cc.max()))

# how much of S is explained by D and vice versa
print("corr(S,D) = %.4f"%np.corrcoef(S[:2000000],D[:2000000])[0,1])

# ---- PNG writer ----
def write_png(path, rgb):
    h,w,_=rgb.shape
    raw=b''.join(b'\x00'+rgb[i].tobytes() for i in range(h))
    def chunk(t,d):
        c=struct.pack('>I',len(d))+t+d
        return c+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    png=b'\x89PNG\r\n\x1a\n'
    png+=chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))
    png+=chunk(b'IDAT',zlib.compress(raw,6))
    png+=chunk(b'IEND',b'')
    open(path,'wb').write(png)
    print("wrote",path,w,"x",h)

def spec(x, nfft, hop, t0, t1, out, flo=0, fhi=24000, cmap='gray', gamma=1.0, logdb=True):
    s=int(t0*sr); e=min(int(t1*sr), len(x))
    x=x[s:e].astype(np.float32)
    win=np.hanning(nfft).astype(np.float32)
    nfr=(len(x)-nfft)//hop
    if nfr<=0: print("no frames"); return
    M=np.empty((nfr, nfft//2+1), dtype=np.float32)
    for i in range(nfr):
        seg=x[i*hop:i*hop+nfft]*win
        M[i]=np.abs(np.fft.rfft(seg))
    f=np.fft.rfftfreq(nfft,1/sr)
    sel=(f>=flo)&(f<=fhi)
    M=M[:,sel][:, ::-1]   # low freq at bottom
    if logdb:
        M=20*np.log10(M+1e-9)
        lo,hi=np.percentile(M,5),np.percentile(M,99.5)
    else:
        lo,hi=M.min(),M.max()
    M=np.clip((M-lo)/(hi-lo+1e-9),0,1)**gamma
    img=(M*255).astype(np.uint8)
    img=np.repeat(np.repeat(img,2,axis=0),2,axis=1)
    rgb=np.stack([img]*3,axis=-1)
    write_png(out, rgb)

print("\n=== D spectrograms ===")
spec(D, 2048, 256, 0, 20, '/home/zerotwo/isctf4/vs/d_low_0_20.png', 0, 2000, gamma=1.0)
spec(D, 2048, 256, 0, 20, '/home/zerotwo/isctf4/vs/d_full_0_20.png', 0, 24000, gamma=1.0)
spec(D, 1024, 128, 0, 6,  '/home/zerotwo/isctf4/vs/d_vlow_0_6.png', 0, 1000, gamma=1.2)
spec(S, 2048, 256, 0, 20, '/home/zerotwo/isctf4/vs/s_low_0_20.png', 0, 2000, gamma=1.0)

# energy in D over time, per second
print("\n=== per-second rms of D and S ===")
for sec in range(0,192,8):
    seg=slice(sec*sr,(sec+8)*sr)
    print("  t=%3d-%3d  D=%.4f S=%.4f"%(sec,sec+8,D[seg].std(),S[seg].std()))
