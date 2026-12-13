#!/usr/bin/env python3
# seedlink.py -- decisive test: are transfer_id / session_id PRNG output of 0x51A7C3D1?
# If yes, they are protocol-visible keys and can drive audio descrambling.
import struct, hashlib, zlib
SEED=0x51A7C3D1
TID=bytes.fromhex('99b032f7b6a894cc')            # 8 bytes, from header + X-Transfer-Id
SID=bytes.fromhex('f052a212e75d457ff4ea1040ce22d148')  # 16 bytes, b64url of token
print("TID",TID.hex(),"SID",SID.hex())

# ---------- PRNG generators producing a byte stream ----------
def mt19937_bytes(seed,n):
    # python's random uses mt19937 with different seeding; use numpy RandomState (C init_genrand)
    import numpy as np
    rs=np.random.RandomState(seed & 0xFFFFFFFF)
    return rs.bytes(n)  # RandomState.bytes exists in newer numpy? fallback below
class G: pass
def streams(seed,n=256):
    out={}
    import numpy as np
    # numpy RandomState: raw uint32 stream, little-endian and big-endian
    rs=np.random.RandomState(seed & 0xFFFFFFFF)
    u=rs.randint(0,2**32,size=(n//4)+8,dtype=np.uint64).astype(np.uint32)
    out['mt_le32']=u.tobytes()
    out['mt_be32']=b''.join(struct.pack('>I',int(x)) for x in u)
    out['mt_lo8']=bytes(int(x)&0xFF for x in u)
    out['mt_hi8']=bytes((int(x)>>24)&0xFF for x in u)
    # python random.Random (init_by_array seeding) 32-bit words
    import random
    r=random.Random(seed)
    w=[r.getrandbits(32) for _ in range(n//4+8)]
    out['py_le32']=b''.join(struct.pack('<I',x) for x in w)
    out['py_be32']=b''.join(struct.pack('>I',x) for x in w)
    out['py_lo8']=bytes(x&0xFF for x in w)
    out['py_hi8']=bytes((x>>24)&0xFF for x in w)
    # glibc rand (TYPE_3 additive feedback) — emulate glibc random()
    def glibc(seed,m):
        r_=[0]*34
        r_[0]=seed
        for i in range(1,31):
            hi=(r_[i-1]//127773); lo=r_[i-1]-hi*127773
            word=16807*lo-2836*hi
            if word<0: word+=2147483647
            r_[i]=word
        for i in range(31,34): r_[i]=r_[i-31]
        idx=34
        buf=list(r_)
        vals=[]
        for _ in range(m):
            buf.append((buf[idx-31]+buf[idx-3])&0xFFFFFFFF)
            vals.append((buf[idx]>>1)&0x7FFFFFFF)
            idx+=1
        return vals
    gv=glibc(seed,n//4+8)
    out['glibc_le32']=b''.join(struct.pack('<I',x) for x in gv)
    out['glibc_be32']=b''.join(struct.pack('>I',x) for x in gv)
    out['glibc_lo8']=bytes(x&0xFF for x in gv)
    out['glibc_hi8']=bytes((x>>23)&0xFF for x in gv)
    # xorshift32
    s=seed&0xFFFFFFFF; xv=[]
    for _ in range(n//4+8):
        s^=(s<<13)&0xFFFFFFFF; s^=s>>17; s^=(s<<5)&0xFFFFFFFF
        xv.append(s&0xFFFFFFFF)
    out['xs_le32']=b''.join(struct.pack('<I',x) for x in xv)
    out['xs_be32']=b''.join(struct.pack('>I',x) for x in xv)
    out['xs_lo8']=bytes(x&0xFF for x in xv)
    # LCGs
    for name,(a,c,m) in {'lcg_nr':(1103515245,12345,2**31),'lcg_ansi':(1103515245,12345,2**32),
                         'lcg_msvc':(214013,2531011,2**32)}.items():
        s=seed; vs=[]
        for _ in range(n//4+8):
            s=(a*s+c)%m; vs.append(s&0xFFFFFFFF)
        out[name+'_le32']=b''.join(struct.pack('<I',x) for x in vs)
        out[name+'_lo8']=bytes(x&0xFF for x in vs)
        out[name+'_hi8']=bytes((x>>24)&0xFF for x in vs)
    # seed as repeated bytes
    out['seed_rep_le']=(struct.pack('<I',seed)*((n//4)+2))
    out['seed_rep_be']=(struct.pack('>I',seed)*((n//4)+2))
    return out

st=streams(SEED,512)
print("\n---- search TID/SID as substring of PRNG byte streams (any window offset) ----")
found=False
for name,buf in st.items():
    for target,tname in ((TID,'TID'),(SID,'SID')):
        for rev in (False,True):
            t=target[::-1] if rev else target
            k=buf.find(t)
            if k>=0:
                found=True
                print(f"  !! FOUND {tname} in {name} at offset {k} (rev={rev})")
print("  result:","FOUND" if found else "NO MATCH in any stream")

print("\n---- byte-wise: is TID/SID equal to first N bytes of any stream? ----")
for name,buf in st.items():
    if buf[:8]==TID: print(f"  !! TID == head of {name}")
    if buf[:16]==SID: print(f"  !! SID == head of {name}")

print("\n---- also: are TID/SID consistent with being derived from each other? ----")
cands={'md5(TID)':hashlib.md5(TID).hexdigest(),'sha256(TID)':hashlib.sha256(TID).hexdigest(),
       'md5(SID)':hashlib.md5(SID).hexdigest(),'sha256(SID)':hashlib.sha256(SID).hexdigest(),
       'md5(TID+seed_le)':hashlib.md5(TID+struct.pack('<I',SEED)).hexdigest(),
       'md5(seed_le+TID)':hashlib.md5(struct.pack('<I',SEED)+TID).hexdigest(),
       'crc32(TID)':format(zlib.crc32(TID),'08x'),'crc32(SID)':format(zlib.crc32(SID),'08x')}
for k,v in cands.items():
    tag=[]
    if SID.hex() in v or v in SID.hex(): tag.append('SID')
    if TID.hex() in v or v in TID.hex(): tag.append('TID')
    print(f"  {k:20s} {v}  {'<<'+','.join(tag) if tag else ''}")

print("\n---- XOR relations ----")
print("  TID ^ seed_le32 repeated :",(bytes(a^b for a,b in zip(TID,struct.pack('<I',SEED)*2))).hex())
print("  SID ^ seed_le32 repeated :",(bytes(a^b for a,b in zip(SID,struct.pack('<I',SEED)*4))).hex())
print("  TID[:8] first 8 of SID   :",TID==SID[:8], (TID==SID[8:]))
print("  seed dec/hex             :",SEED, hex(SEED))
