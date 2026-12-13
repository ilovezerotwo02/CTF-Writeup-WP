import numpy as np
EXP=np.zeros(512,dtype=np.uint8); LOG=np.zeros(256,dtype=np.int32)
x=1
for i in range(255):
    EXP[i]=x; LOG[x]=i
    x<<=1
    if x&0x100: x^=0x11d
for i in range(255,512): EXP[i]=EXP[i-255]
def gmul(a,b):
    a,b=np.broadcast_arrays(np.asarray(a,dtype=np.uint8),np.asarray(b,dtype=np.uint8))
    a=np.ascontiguousarray(a); b=np.ascontiguousarray(b)
    r=np.zeros(a.shape,dtype=np.uint8)
    nz=(a!=0)&(b!=0)
    r[nz]=EXP[(LOG[a[nz]]+LOG[b[nz]])%255]
    return r
def ginv(a): return EXP[(255-LOG[a])%255]
