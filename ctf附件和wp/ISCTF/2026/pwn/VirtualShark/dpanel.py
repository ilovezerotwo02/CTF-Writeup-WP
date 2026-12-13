import numpy as np, zlib, struct

VS='/home/zerotwo/isctf4/vs/'
a=np.load(VS+'audio.npy').astype(np.float32)
L=a[:,0]; R=a[:,1]
S=(L+R)/2.0; D=(L-R)/2.0
sr=48000

def write_png(path, gray):
    h,w=gray.shape
    g=np.stack([gray]*3,axis=-1)
    raw=b''.join(b'\x00'+g[i].tobytes() for i in range(h))
    def chunk(t,d):
        c=struct.pack('>I',len(d))+t+d
        return c+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    png=b'\x89PNG\r\n\x1a\n'
    png+=chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))
    png+=chunk(b'IDAT',zlib.compress(raw,6))
    png+=chunk(b'IEND',b'')
    open(path,'wb').write(png)
    print("wrote %s %dx%d"%(path,w,h))

def spec(x,t0,t1,out,flo=0,fhi=4000,W=1800,H=600,dyn=48,nfft=1024):
    s=int(t0*sr); e=min(int(t1*sr),len(x))
    x=x[s:e].astype(np.float32)
    win=np.hanning(nfft).astype(np.float32)
    nfr=max(1,(len(x)-nfft)//(nfft//4))
    hop=max(1,(len(x)-nfft)//nfr)
    M=np.empty((nfr,nfft//2+1),dtype=np.float32)
    for i in range(nfr):
        M[i]=np.abs(np.fft.rfft(x[i*hop:i*hop+nfft]*win))
    f=np.fft.rfftfreq(nfft,1/sr)
    sel=(f>=flo)&(f<=fhi)
    M=20*np.log10(M[:,sel]+1e-9)[::-1]
    yi=np.linspace(0,M.shape[0]-1,H).astype(int)
    xi=np.linspace(0,M.shape[1]-1,W).astype(int)
    M=M[np.ix_(yi,xi)]
    hi=np.percentile(M,99.0)
    M=np.clip((M-(hi-dyn))/dyn,0,1)
    write_png(out,(M*255).astype(np.uint8))

# D panels: 0-125s in 5 panels of 25s, 0-4000Hz
for k in range(5):
    spec(D,k*25,(k+1)*25,VS+'Dp%d.png'%k,0,4000,W=1800,H=600)
# D 0-8000 for panel 0
spec(D,0,25,VS+'Dwide0.png',0,8000,W=1800,H=600)
print("done")
