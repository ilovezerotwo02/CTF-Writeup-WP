#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import pickle, binascii, struct, numpy as np
VS="/home/zerotwo/isctf4/vs"
out=[]
def P(*a):
    s=" ".join(str(x) for x in a); out.append(s); print(s)

st, chunks = pickle.load(open(VS+"/_chunks.pkl","rb"))
P("=== marker / crc anomalies per id ===")
anom=[]
for i in sorted(chunks):
    b=chunks[i]
    mk=b[22:24]; crc=struct.unpack(">I",b[24:28])[0]; body=b[28:]
    real=binascii.crc32(body)&0xFFFFFFFF
    if mk!=b"\xcd\xcb" or real!=crc:
        anom.append(i)
        P("id=%3d marker=%s crc_hdr=%08x crc_real=%08x bodylen=%d flags=%02x" %
          (i, mk.hex(), crc, real, len(body), b[5]))
P("anomalous ids:", anom)

# Are anomalous bodies duplicates / swaps of other bodies?
P("=== duplicate body search ===")
import hashlib
h={}
for i in sorted(chunks):
    body=chunks[i][28:]
    d=hashlib.sha256(body).hexdigest()[:16]
    h.setdefault(d,[]).append(i)
dups={k:v for k,v in h.items() if len(v)>1}
P("duplicate body-hash groups:", dups)

for i in anom:
    body=chunks[i][28:]
    for j in sorted(chunks):
        if j==i: continue
        if chunks[j][28:]==body:
            P("  chunk",i,"body == chunk",j,"body")
    
P("=== do anomalous bodies appear elsewhere in the wav ===")
# reconstruct
full=b"".join(chunks[i][28:] for i in sorted(chunks))
P("recon len", len(full))
for i in anom:
    body=chunks[i][28:]
    pos=full.find(body)
    P("  body of",i,"found in recon at",pos,"(expected ~%d)"%(i*52711))
    # count occurrences
    c=0; s=0
    while True:
        p=body.find(b"\x00"*16)
        break
    P("   first16", body[:16].hex())

P("=== byte-level XOR of anomalous body vs neighbouring expected audio ===")
data=full[44:]
x=np.frombuffer(data,dtype="<i2")
P("int16 count", len(x))
for i in anom:
    off=i*52711
    seg=x[off//2:(off+52711)//2]
    P("id",i,"sample offset",off//2,"absmean=%.1f"%(np.abs(seg.astype(np.int64)).mean()))
P("global absmean=%.1f"%(np.abs(x.astype(np.int64)).mean()))

open(VS+"/_anomchunks.txt","w").write("\n".join(out))
