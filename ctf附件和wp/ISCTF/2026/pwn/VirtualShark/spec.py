import numpy as np, zlib, struct, sys

def write_png(path, arr):
    h,w = arr.shape
    raw=bytearray()
    for i in range(h):
        raw.append(0)
        raw+=arr[i].tobytes()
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
def spec(x, nfft, hop):
    n=(len(x)-nfft)//hop
    win=np.hanning(nfft).astype(np.float32)
    out=np.empty((n, nfft//2+1), dtype=np.float32)
    B=256
    for s in range(0,n,B):
        e=min(s+B,n)
        idx=np.arange(nfft)[None,:]+hop*np.arange(s,e)[:,None]%hop if False else None
        frames=np.stack([x[s*hop+i*hop : s*hop+i*hop+nfft] for i in range(e-s)])
        out[s:e]=np.abs(np.fft.rfft(frames*win, axis=1))
    return out

def save(name, M):
    M=20*np.log10(M+1e-3)
    lo,hi=np.percentile(M,5),M.max()
    M=np.clip(M,lo,hi)
    M=(M-lo)/(hi-lo)*255
    img=M.T[::-1].astype(np.uint8)
    write_png(name, img)
    print("wrote",name,img.shape)

# skip leading silence
x=a[:,0].astype(np.float32)/32768.0
# find first non-silent
env=np.abs(x)
nz=np.nonzero(env>1e-3)[0]
print("first sound at", nz[0] if len(nz) else None, "of", len(x))
print("last sound at", nz[-1] if len(nz) else None)
start=max(0,(nz[0]//48000)*48000)
print("start sec", start/48000)

M=spec(x[start:start+48000*30], 2048, 256)
save('/mnt/d/桌面/笔记/src/isctf/pwn/VirtualShark/sp_L_30s_fft2048.png', M)
np.save('/home/zerotwo/isctf4/vs/specL.npy', M)
