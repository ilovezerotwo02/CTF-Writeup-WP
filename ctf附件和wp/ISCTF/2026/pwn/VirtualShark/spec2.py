import numpy as np, zlib, struct

def write_png(path, arr):
    h,w = arr.shape
    raw=bytearray()
    for i in range(h):
        raw.append(0); raw+=arr[i].tobytes()
    def chunk(t,d):
        c=struct.pack('>I',len(d))+t+d
        return c+struct.pack('>I', zlib.crc32(t+d)&0xffffffff)
    png=b'\x89PNG\r\n\x1a\n'
    png+=chunk(b'IHDR', struct.pack('>IIBBBBB', w,h,8,0,0,0,0))
    png+=chunk(b'IDAT', zlib.compress(bytes(raw),6))
    png+=chunk(b'IEND', b'')
    open(path,'wb').write(png)

a=np.load('/home/zerotwo/isctf4/vs/audio.npy')
sr=48000
x=a[:,0].astype(np.float32)/32768.0

def spec_band(x, f0, f1, nfft=4096, hop=None, t0=0.0, t1=None, maxw=5000):
    hop = hop or nfft//8
    i0=int(t0*sr); i1=int(t1*sr) if t1 else len(x)
    seg=x[i0:i1]
    n=(len(seg)-nfft)//hop
    win=np.hanning(nfft).astype(np.float32)
    M=np.empty((nfft//2+1, n), dtype=np.float32)
    B=512
    for s in range(0,n,B):
        e=min(s+B,n)
        frames=np.stack([seg[(s+i)*hop:(s+i)*hop+nfft] for i in range(e-s)])
        M[:, s:e]=np.abs(np.fft.rfft(frames*win, axis=1)).T
    freqs=np.fft.rfftfreq(nfft,1/sr)
    lo=np.searchsorted(freqs,f0); hi=np.searchsorted(freqs,f1)
    M=M[lo:hi]
    return M, freqs[lo:hi], nfft, hop

def save(name, M, lo_p=5, hi_p=99.9):
    D=20*np.log10(M+1e-6)
    lo=np.percentile(D,lo_p); hi=np.percentile(D,hi_p)
    D=np.clip(D,lo,hi); D=(D-lo)/(hi-lo)*255
    img=D[::-1].astype(np.uint8)
    write_png(name, img)
    print("wrote",name,img.shape)

M,f,nfft,hop=spec_band(x, 0, 4000, 4096, 512, 0, 20)
print("freqs",f[0],f[-1],"bins",len(f),"frames",M.shape[1], "dt=%.4f s"%(hop/sr))
save('/mnt/d/桌面/笔记/src/isctf/pwn/VirtualShark/sp_low_0_20s.png', M)
M2,_,_,_=spec_band(x, 0, 4000, 4096, 512, 20, 40)
save('/mnt/d/桌面/笔记/src/isctf/pwn/VirtualShark/sp_low_20_40s.png', M2)
M3,_,_,_=spec_band(x, 0, 4000, 4096, 512, 90, 100)
save('/mnt/d/桌面/笔记/src/isctf/pwn/VirtualShark/sp_low_90_100s.png', M3)
