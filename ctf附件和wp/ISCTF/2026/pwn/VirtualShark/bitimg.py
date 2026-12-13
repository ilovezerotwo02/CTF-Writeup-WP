#!/usr/bin/env python3
# bitimg.py -- render bit-planes as grayscale IMAGES (never done before; only stats were done).
# 1 bit per sample. A hidden LSB payload or a bit-plane image shows up visually.
import numpy as np, zlib, struct
W='/home/zerotwo/isctf4/vs/'
raw=open(W+'out2.wav','rb').read()
pcm=np.frombuffer(raw[44:],dtype='<i2').reshape(-1,2)
Li=pcm[:,0].astype(np.int64);Ri=pcm[:,1].astype(np.int64)
S=(Li+Ri)//2; D=Li-Ri
N=len(Li)
print(f"N={N}")

def write_png(path,gray,width,height):
    a=np.asarray(gray,dtype=np.uint8)
    if a.size<width*height: a=np.pad(a,(0,width*height-a.size),constant_values=0)
    a=a[:width*height].reshape(height,width)
    hdr=b'\x89PNG\r\n\x1a\n'
    def chunk(t,d):
        c=struct.pack('>I',len(d))+t+d
        return c+struct.pack('>I',zlib.crc32(t+d)&0xFFFFFFFF)
    ihdr=struct.pack('>IIBBBBB',width,height,8,0,0,0,0)
    body=b''.join(b'\x00'+a[r].tobytes() for r in range(height))
    open(path,'wb').write(hdr+chunk(b'IHDR',ihdr)+chunk(b'IDAT',zlib.compress(body,6))+chunk(b'IEND',b''))

def render(tag,x,planes=(0,1,2,3)):
    for p in planes:
        b=((x>>p)&1).astype(np.uint8)*255
        # try several aspect ratios
        for w in (4096,3072,8192,6144,2048):
            h=N//w
            if h<50 or h>4000: continue
            write_png(W+f'BP_{tag}_b{p}_{w}x{h}.png',b,w,h)
            print(f"  BP_{tag}_b{p}_{w}x{h}.png  ones={b.mean()/255:.4f}")

for tag,x in (('L',Li),('R',Ri),('S',S),('D',D),('X',Li^Ri)):
    render(tag,x,planes=(0,1,2))

# 2-bit combined planes as 0/85/170/255
for tag,x in (('L',Li),('D',D),('S',S),('X',Li^Ri)):
    v=(((x>>0)&1)|(((x>>1)&1)<<1)).astype(np.uint8)*85
    for w in (4096,3072,6144):
        h=N//w
        if h<50 or h>4000: continue
        write_png(W+f'BP2_{tag}_lo2_{w}x{h}.png',v,w,h)
        print(f"  BP2_{tag}_lo2_{w}x{h}.png")
print("done")
