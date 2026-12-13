import numpy as np, zlib, struct, collections, binascii

# verify CRC assumption on chunk header
import pickle
start,chunks=pickle.load(open('/home/zerotwo/isctf4/vs/_chunks.pkl','rb'))
for cid in (0,1,2,699):
    b=chunks[cid]
    body=b[28:]
    c=b[24:28]
    print(cid, "stored", c.hex(), "crc32(body)", hex(binascii.crc32(body)&0xffffffff), "crc32(hdr+body)", hex(binascii.crc32(b[:24]+body)&0xffffffff))
print("const8", chunks[0][6:14].hex(), "marker", chunks[0][22:24].hex())

a=np.load('/home/zerotwo/isctf4/vs/audio.npy')
L=a[:,0].astype(np.int32); R=a[:,1].astype(np.int32)
print("shape",a.shape)
for name,X in (('L',L),('R',R)):
    for bits in (1,2,3,4,8):
        m=(1<<bits)-1
        v=(X & m)
        cnt=np.bincount(v.ravel(), minlength=1<<bits)
        print(name,"bits",bits,"hist", cnt.tolist()[:16])
