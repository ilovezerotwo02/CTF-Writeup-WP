#!/usr/bin/env python3
# batch1.py -- four untested high-value hypotheses in one pass.
#  A) does the actual HTTP chunk fetch order match the 'order' array in /api/start?
#  B) session_id/transfer_id vs md5/sha256 over a dictionary (incl. seed forms)
#  C) RC4 / ChaCha20 / AES-CTR keystream derived from seed, XORed over wav body
#  D) proper PRNG permutation LSB extraction (full Fisher-Yates over all samples)
import pickle, json, hashlib, struct, itertools
import numpy as np
W='/home/zerotwo/isctf4/vs/'
SEED=0x51A7C3D1

print("="*70); print("A) ACTUAL FETCH ORDER vs order ARRAY")
st,chunks=pickle.load(open(W+'_chunks.pkl','rb'))
j=json.loads(st.decode())
order=j['order']
print("order[:12]",order[:12])
# rebuild actual request sequence from the reassembled connections
import re
conns=pickle.load(open(W+'_conns.pkl','rb'))
seq=[]
pat=re.compile(rb'GET\s+/api/chunk/[^/\s]+/(\d+)')
for key,c2s,s2c in conns:
    if not c2s: continue
    m=pat.search(c2s)
    if not m: continue
    seq.append(int(m.group(1)))
print("GET count:",len(seq),"distinct:",len(set(seq)))
print("actual seq[:12]",seq[:12])
print("matches order array:", seq==order)
if seq!=order:
    n=min(len(seq),len(order))
    diffs=[i for i in range(n) if seq[i]!=order[i]]
    print("mismatch positions:",len(diffs),"first 20:",diffs[:20])
    print("is permutation of same set:",sorted(seq)==sorted(order))
    # is the actual seq a rotation / reverse / sorted?
    print("actual sorted ascending?",seq==sorted(seq),"descending?",seq==sorted(seq,reverse=True))
    print("order sorted ascending?",order==sorted(order))
    # diff bit stream
    bits=[1 if seq[i]!=order[i] else 0 for i in range(n)]
    print("diff-bit ones:",sum(bits),"/",n)
    print("diff bits as bytes:",bytes(int(''.join(map(str,bits[i:i+8])),2) for i in range(0,n-n%8,8))[:64])

print("="*70); print("B) HASH DICTIONARY on session_id / transfer_id")
sid_b='f052a212e75d457ff4ea1040ce22d148'
tid_b='99b032f7b6a894cc'
words=[]
base=["51A7C3D1","51a7c3d1","0x51A7C3D1","0X51A7C3D1","1370003921","B1ueSh@rk","b1uesh@rk",
      "B1ueShark","VirtualShark","virtualshark","virtual_shark","bit","1ch0","ISCTF","isctf",
      "8FKiEuddRX_06hBAziLRSA","99b032f7b6a894cc","52711","52683","700","1152","8003","RWV1",
      "BlueShark","B1ueSh@rk VR","VR","seed","key","flag"]
for b in base:
    words.append(b)
    words.append(b+"\n")
    words.append(b.lower()); words.append(b.upper())
for w in words:
    for enc in (w.encode(),):
        for name,h in (("md5",hashlib.md5(enc).hexdigest()),
                       ("sha256",hashlib.sha256(enc).hexdigest())):
            if h[:32]==sid_b: print("  !! session_id =",name,w)
            if h[:16]==tid_b: print("  !! transfer_id =",name,w)
for v in (SEED,):
    for pack in (struct.pack('<I',v),struct.pack('>I',v),struct.pack('<Q',v),struct.pack('>Q',v)):
        for name,h in (("md5",hashlib.md5(pack).hexdigest()),
                       ("sha256",hashlib.sha256(pack).hexdigest())):
            if h[:32]==sid_b: print("  !! session_id =",name,"of",pack.hex())
            if h[:16]==tid_b: print("  !! transfer_id =",name,"of",pack.hex())
print("  (no '!!' line above = no match)")

print("="*70); print("C) seed-derived stream ciphers over wav body")
raw=open(W+'out2.wav','rb').read()[44:]
MAGICS=[b'ISCTF{',b'ISCTF',b'flag{',b'CTF{',b'\x89PNG',b'PK\x03\x04',b'%PDF',b'\x7fELF',b'GIF89a',b'BZh9',b'Rar!']
def scan(buf,tag):
    hits=[]
    for m in MAGICS:
        k=buf.find(m)
        if k>=0: hits.append((m,k))
    return hits
def rc4(key,n):
    S=list(range(256)); j2=0
    for i in range(256):
        j2=(j2+S[i]+key[i%len(key)])&0xFF
        S[i],S[j2]=S[j2],S[i]
    out=bytearray(n); i=j2=0
    for k in range(n):
        i=(i+1)&0xFF; j2=(j2+S[i])&0xFF
        S[i],S[j2]=S[j2],S[i]
        out[k]=S[(S[i]+S[j2])&0xFF]
    return bytes(out)
keys={
 'LE32':struct.pack('<I',SEED), 'BE32':struct.pack('>I',SEED),
 'hexL':b'51a7c3d1','hexU':b'51A7C3D1','dec':b'1370003921',
 'LE32+tok':struct.pack('<I',SEED)+b'8FKiEuddRX_06hBAziLRSA',
 'LE32+tid':struct.pack('<I',SEED)+bytes.fromhex('99b032f7b6a894cc'),
}
L=min(len(raw),400000)
for kn,kv in keys.items():
    ks=rc4(kv,L)
    out=bytes(a^b for a,b in zip(raw[:L],ks))
    h=scan(out,f"rc4 {kn}")
    pr=sum(1 for c in out[:4096] if 32<=c<127)/4096.0
    print(f"  rc4 {kn:12s} printable(4k) {pr:.3f}  hits {h}")
# chacha20 with seed in key/nonce
def rotl(v,n): return ((v<<n)|(v>>(32-n)))&0xFFFFFFFF
def qr(x,a,b,c,d):
    x[a]=(x[a]+x[b])&0xFFFFFFFF; x[d]^=x[a]; x[d]=rotl(x[d],16)
    x[c]=(x[c]+x[d])&0xFFFFFFFF; x[b]^=x[c]; x[b]=rotl(x[b],12)
    x[a]=(x[a]+x[b])&0xFFFFFFFF; x[d]^=x[a]; x[d]=rotl(x[d],8)
    x[c]=(x[c]+x[d])&0xFFFFFFFF; x[b]^=x[c]; x[b]=rotl(x[b],7)
def chacha_block(key,nonce,counter):
    c=[0x61707865,0x3320646e,0x79622d32,0x6b206574]
    st=c+list(struct.unpack('<8I',key))+[counter]+list(struct.unpack('<3I',nonce))
    w=st[:]
    for _ in range(10):
        qr(w,0,4,8,12); qr(w,1,5,9,13); qr(w,2,6,10,14); qr(w,3,7,11,15)
        qr(w,0,5,10,15); qr(w,1,6,11,12); qr(w,2,7,8,13); qr(w,3,4,9,14)
    return struct.pack('<16I',*[(w[i]+st[i])&0xFFFFFFFF for i in range(16)])
def chacha_stream(key,nonce,n):
    out=b''; ctr=0
    while len(out)<n:
        out+=chacha_block(key,nonce,ctr); ctr+=1
    return out[:n]
K1=struct.pack('<I',SEED)+b'\x00'*28
N1=struct.pack('<I',SEED)+b'\x00'*8
ks=chacha_stream(K1,N1,min(len(raw),1<<20))
out=bytes(a^b for a,b in zip(raw[:len(ks)],ks))
print(f"  chacha20 key=seed||0 nonce=seed||0  printable(4k) {sum(1 for c in out[:4096] if 32<=c<127)/4096.0:.3f}  hits {scan(out,'chacha')}")
K2=b'\x00'*28+struct.pack('<I',SEED)
ks=chacha_stream(K2,N1,len(out))
out2=bytes(a^b for a,b in zip(raw[:len(ks)],ks))
print(f"  chacha20 key=0||seed      printable(4k) {sum(1 for c in out2[:4096] if 32<=c<127)/4096.0:.3f}  hits {scan(out2,'chacha2')}")

print("="*70); print("D) PRNG permutation LSB extraction (full shuffle)")
pcm=np.frombuffer(raw,dtype='<i2').reshape(-1,2)
N=len(pcm)
print("samples:",N)
for viewname,view in (('L',pcm[:,0]),('R',pcm[:,1]),
                      ('S',((pcm[:,0].astype(np.int32)+pcm[:,1])//2).astype(np.int16)),
                      ('D',((pcm[:,0].astype(np.int32)-pcm[:,1])//2).astype(np.int16))):
    b=np.bitwise_and(view.astype(np.int32),1).astype(np.uint8)
    for modname in ('mt','lcg','xs'):
        if modname=='mt':
            rng=np.random.RandomState(SEED)
            # Fisher-Yates on int32 array is heavy; use rng.permutation of indices
            perm=rng.permutation(N)
        elif modname=='lcg':
            s=SEED; perm=np.empty(N,dtype=np.int64)
            for i in range(N):
                s=(1103515245*s+12345)&0x7FFFFFFF
                perm[i]=s%N
        else:
            s=SEED&0xFFFFFFFF; perm=np.empty(N,dtype=np.int64)
            for i in range(N):
                s^= (s<<13)&0xFFFFFFFF; s^= s>>17; s^=(s<<5)&0xFFFFFFFF
                perm[i]=s%N
        bits=b[perm[:8192]]
        for order_name in ('msb','lsb'):
            for pol in (0,1):
                bb=bits if pol==0 else 1-bits
                if order_name=='msb':
                    by=bytes(int(''.join(map(str,bb[i:i+8])),2) for i in range(0,8192,8))
                else:
                    by=bytes(int(''.join(map(str,bb[i:i+8][::-1])),2) for i in range(0,8192,8))
                h=scan(by,'')
                pr=sum(1 for c in by if 32<=c<127)/len(by)
                if h or pr>0.80:
                    print(f"  !! {viewname} {modname} {order_name} pol{pol} printable {pr:.3f} hits {h}")
    print(f"  {viewname}: done")
print("\nDONE")
