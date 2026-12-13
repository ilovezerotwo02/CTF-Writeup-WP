import numpy as np, zlib, struct

a=np.load('/home/zerotwo/isctf4/vs/audio.npy').astype(np.float32)
L=a[:,0]; R=a[:,1]
S=(L+R)/2.0; D=(L-R)/2.0
sr=48000

def write_png(path, gray):
    h,w=gray.shape
    if gray.ndim==2: gray=np.stack([gray]*3,axis=-1)
    raw=b''.join(b'\x00'+gray[i].tobytes() for i in range(h))
    def chunk(t,d):
        c=struct.pack('>I',len(d))+t+d
        return c+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    png=b'\x89PNG\r\n\x1a\n'
    png+=chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))
    png+=chunk(b'IDAT',zlib.compress(raw,6))
    png+=chunk(b'IEND',b'')
    open(path,'wb').write(png)
    print("wrote %s  %dx%d"%(path,w,h))

def spec_img(x, nfft, t0, t1, out, flo, fhi, W=1500, H=500, gamma=1.0, dyn=60):
    s=int(t0*sr); e=min(int(t1*sr), len(x))
    x=x[s:e].astype(np.float32)
    win=np.hanning(nfft).astype(np.float32)
    nfr=max(1,(len(x)-nfft)//(nfft//4))
    hop=max(1,(len(x)-nfft)//nfr)
    M=np.empty((nfr, nfft//2+1), dtype=np.float32)
    for i in range(nfr):
        M[i]=np.abs(np.fft.rfft(x[i*hop:i*hop+nfft]*win))
    f=np.fft.rfftfreq(nfft,1/sr)
    sel=(f>=flo)&(f<=fhi)
    M=20*np.log10(M[:,sel]+1e-9)
    M=M[::-1]                       # low freq bottom
    # resample to H rows, W cols
    yi=(np.linspace(0,M.shape[0]-1,H)).astype(int)
    xi=(np.linspace(0,M.shape[1]-1,W)).astype(int)
    M=M[np.ix_(yi,xi)]
    hi=np.percentile(M,99.0)
    M=np.clip((M-(hi-dyn))/dyn,0,1)**gamma
    write_png(out,(M*255).astype(np.uint8))

print("=== full-length spectrograms ===")
spec_img(D, 1024, 0, 192, '/home/zerotwo/isctf4/vs/D_full.png',   0, 24000, H=500)
spec_img(S, 1024, 0, 192, '/home/zerotwo/isctf4/vs/S_full.png',   0, 24000, H=500)
spec_img(D, 2048, 0, 192, '/home/zerotwo/isctf4/vs/D_low.png',    0, 4000,  H=500)
spec_img(S, 2048, 0, 192, '/home/zerotwo/isctf4/vs/S_low.png',    0, 4000,  H=500)
spec_img(D, 4096, 0, 192, '/home/zerotwo/isctf4/vs/D_vlow.png',   0, 1200,  H=400)

# ---- is D speech? pitch track of D band 60-400Hz ----
print("\n=== D band energy by 100Hz bands (dB, rel to peak) ===")
nfft=8192; win=np.hanning(nfft).astype(np.float32)
n=len(D)//nfft
acc=np.zeros(nfft//2+1)
for i in range(0, n, 7):
    acc+=np.abs(np.fft.rfft(D[i*nfft:(i+1)*nfft]*win))
acc/=max(1,len(range(0,n,7)))
f=np.fft.rfftfreq(nfft,1/sr)
acc/=acc.max()
for lo in range(0,4000,200):
    m=(f>=lo)&(f<lo+200)
    print("  %4d-%4d Hz: %.1f dB"%(lo,lo+200,20*np.log10(acc[m].mean()+1e-12)))

# ---- envelope modulation spectrum of D (symbol rate detection) ----
print("\n=== envelope modulation spectrum of D ===")
env=np.abs(D)
env=env-env.mean()
nfft2=1<<16
E=np.abs(np.fft.rfft(env[:nfft2]*np.hanning(nfft2)))
fE=np.fft.rfftfreq(nfft2,1/sr)
for lo,hi in [((1,10)),((10,50)),((50,200)),((200,1000)),((1000,4000))]:
    pass
idx=[(1,10),(10,50),(50,200),(200,1000),(1000,4000),(4000,12000)]
for lo,hi in idx:
    m=(fE>=lo)&(fE<hi)
    print("  %5d-%5d Hz: peak %.1f at %.2f Hz"%(lo,hi,E[m].max(),fE[m][E[m].argmax()]))
