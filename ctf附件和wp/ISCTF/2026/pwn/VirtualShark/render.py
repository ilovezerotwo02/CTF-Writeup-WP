#!/usr/bin/env python3
# render.py -- render audio as 2D image at line-scan geometries
# 6 Hz comb  ->  1152 lines over 192.07 s;  N = 9219456 = 1152 * 8003
import numpy as np, zlib, struct

W='/home/zerotwo/isctf4/vs/'
raw=open(W+'out2.wav','rb').read()
pcm=np.frombuffer(raw[44:],dtype='<i2').reshape(-1,2).astype(np.float64)
L=pcm[:,0];R=pcm[:,1];S=(L+R)/2.0;D=(L-R)/2.0
N=len(S); SR=48000.0
print("N",N)

def write_png(path, arr):
    h,w=arr.shape
    rows=b''.join(b'\x00'+arr[i].tobytes() for i in range(h))
    def chunk(t,d):
        c=struct.pack('>I',len(d))+t+d
        return c+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    png=b'\x89PNG\r\n\x1a\n'
    png+=chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,0,0,0,0))
    png+=chunk(b'IDAT',zlib.compress(rows,6))
    png+=chunk(b'IEND',b'')
    open(path,'wb').write(png)

def norm_img(v):
    """robust per-image normalisation using percentiles"""
    lo,hi=np.percentile(v,[1,99])
    if hi<=lo: hi=lo+1
    return np.clip((v-lo)/(hi-lo)*255,0,255).astype(np.uint8)

def render(x, path, w, h=None, label=""):
    if h is None:
        h=N//w
    n=w*h
    v=x[:n].reshape(h,w)
    img=norm_img(v)
    write_png(path,img)
    # row-to-row similarity: how "image like" is this geometry
    a=v[:,:].astype(np.float64)
    a=(a-a.mean())/ (a.std()+1e-9)
    r=np.mean(np.sum(a[1:]*a[:-1],axis=1)/w)
    print(f"  {label:22s} {w:5d} x {h:6d}  rowcorr {r:+.4f}  -> {path.split('/')[-1]}")
    return r

print("\n=== line-scan render at 6Hz comb geometry ===")
for w in [8003, 8000, 4000, 4001, 2667, 2000, 1600, 1152]:
    h = N//w
    for nm,x in [("S",S),("D",D),("L",L)]:
        render(x, W+f'LS_{nm}_{w}.png', w, h, nm)

print("\n=== also try: 1152 rows exactly, 8003 columns, but per-row DC removed (AC-coupled lines) ===")
for nm,x in [("S",S),("D",D),("L",L),("R",R)]:
    v=x[:1152*8003].reshape(1152,8003).astype(np.float64)
    v=v-v.mean(axis=1,keepdims=True)
    write_png(W+f'LSA_{nm}_1152x8003.png', norm_img(v))
    print(f"  wrote LSA_{nm}_1152x8003.png")
    # row-normalised (each row to its own scale) - reveals structure even if amplitude drifts
    m=np.abs(v).max(axis=1,keepdims=True); m[m<1]=1
    write_png(W+f'LSR_{nm}_1152x8003.png', norm_img(v/m))
    print(f"  wrote LSR_{nm}_1152x8003.png")

print("\n=== per-row statistics (does each line have a sync pulse at the same offset?) ===")
for nm,x in [("S",S),("D",D)]:
    v=x[:1152*8003].reshape(1152,8003).astype(np.float64)
    # cross-correlate each row with the row-mean to find per-row alignment
    M=v.mean(axis=0)
    Mn=(M-M.mean())/(M.std()+1e-9)
    offs=[]
    for i in range(0,1152,23):
        r=v[i]; rn=(r-r.mean())/(r.std()+1e-9)
        c=np.correlate(rn,Mn,'full')
        offs.append(int(np.argmax(c))-(8003-1))
    print(f"  {nm}: row-vs-mean best offsets (sample) {offs[:24]}")
    # absolute per-row max position (sync pulse?)
    am=np.argmax(np.abs(v),axis=1)
    print(f"  {nm}: |max| position per row: median {np.median(am):.0f} p10 {np.percentile(am,10):.0f} p90 {np.percentile(am,90):.0f} std {am.std():.1f}")
