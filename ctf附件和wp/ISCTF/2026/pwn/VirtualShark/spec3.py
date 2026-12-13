import numpy as np, zlib, struct

def write_png(path, arr, gray=True):
    h,w = arr.shape
    raw=bytearray()
    for i in range(h):
        raw.append(0); raw+=arr[i].tobytes()
    def chunk(t,d):
        c=struct.pack('>I',len(d))+t+d
        return c+struct.pack('>I', zlib.crc32(t+d)&0xffffffff)
    png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR', struct.pack('>IIBBBBB', w,h,8,0,0,0,0))
    png+=chunk(b'IDAT', zlib.compress(bytes(raw),6))+chunk(b'IEND', b'')
    open(path,'wb').write(png)

a=np.load('/home/zerotwo/isctf4/vs/audio.npy').astype(np.float32)/32768.0
L=a[:,0]; R=a[:,1]; S=(L+R)/2; D=L-R
sr=48000

def spec(x, nfft=4096, hop=512, fmax=None):
    n=(len(x)-nfft)//hop
    win=np.hanning(nfft).astype(np.float32)
    M=np.empty((nfft//2+1,n),dtype=np.float32)
    B=512
    for s in range(0,n,B):
        e=min(s+B,n)
        fr=np.stack([x[(s+i)*hop:(s+i)*hop+nfft] for i in range(e-s)])
        M[:,s:e]=np.abs(np.fft.rfft(fr*win,axis=1)).T
    f=np.fft.rfftfreq(nfft,1/sr)
    if fmax:
        k=np.searchsorted(f,fmax); return M[:k], f[:k]
    return M,f

def save(name,M,lo_p=5,hi_p=99.5):
    Dm=20*np.log10(M+1e-9)
    lo=np.percentile(Dm,lo_p); hi=np.percentile(Dm,hi_p)
    Dm=np.clip(Dm,lo,hi); Dm=(Dm-lo)/(hi-lo)*255
    img=Dm[::-1].astype(np.uint8)
    write_png(name,img); print("wrote",name,img.shape)

for tag,x in (('S',S),('D',D)):
    M,f=spec(x[0:48000*20],4096,512,8000)
    save('/mnt/d/桌面/笔记/src/isctf/pwn/VirtualShark/sp_%s_0_20s.png'%tag, M)
    np.save('/home/zerotwo/isctf4/vs/spec_%s.npy'%tag, M)
    print(tag,"freq bins",len(f))
