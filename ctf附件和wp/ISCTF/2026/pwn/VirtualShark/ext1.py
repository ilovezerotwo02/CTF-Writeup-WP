import numpy as np, struct, re, sys

RAW='/home/zerotwo/isctf4/vs/out.wav'
b=open(RAW,'rb').read()
# locate data chunk
i=12
data=None
while i+8<=len(b):
    cid=b[i:i+4]; sz=struct.unpack('<I',b[i+4:i+8])[0]
    if cid==b'data':
        data=b[i+8:i+8+sz]; break
    i+=8+sz+(sz&1)
print("data bytes:",len(data))
pcm=np.frombuffer(data,dtype='<i2').reshape(-1,2).astype(np.int32)
L=pcm[:,0]; R=pcm[:,1]
print("samples:",len(L))

chans={
 'L':L, 'R':R,
 'S':(L+R)>>1,
 'D':(L-R)>>1,
 'XOR':L^R,
 'ADD':L+R,
}
magics=[b'ISCTF',b'flag',b'FLAG',b'CTF{',b'PK\x03\x04',b'\x89PNG',b'%PDF',b'{\x22',b'GIF8',b'\xff\xd8\xff',b'7z\xbc\xaf',b'BZh',b'\x1f\x8b',b'Rar!',b'ID3',b'RIFF',b'SQLite']

def bits_of(a, bit):
    return ((a>>bit)&1).astype(np.uint8)

def to_bytes(bits, msb=True):
    n=len(bits)//8
    bits=bits[:n*8].reshape(n,8)
    if msb:
        w=(1<<np.arange(7,-1,-1))
    else:
        w=(1<<np.arange(0,8))
    return (bits*w).sum(axis=1).astype(np.uint8).tobytes()

print("\n=== LSB/bit-plane ASCII scan ===")
found=[]
for name,a in chans.items():
    for bit in range(0,4):
        bits=bits_of(a,bit)
        for msb in (True,False):
            by=to_bytes(bits,msb)
            tag="%s bit%d %s"%(name,bit,'msb' if msb else 'lsb')
            hits=[]
            for m in magics:
                p=by.find(m)
                if p>=0: hits.append((m,p))
            # printable ratio of first 256 bytes
            head=by[:256]
            pr=sum(1 for c in head if 32<=c<127)/max(1,len(head))
            if hits or pr>0.85:
                print("  %-16s printable=%.2f hits=%s"%(tag,pr,hits))
                if hits: found.append((tag,hits,by))

print("\n=== printable-region dump (any run >=8 of printable) ===")
def runs(txt, minlen=8):
    out=[]
    cur=b''
    st=0
    for i,c in enumerate(txt):
        if 32<=c<127:
            if not cur: st=i
            cur+=bytes([c])
        else:
            if len(cur)>=minlen: out.append((st,cur))
            cur=b''
    if len(cur)>=minlen: out.append((st,cur))
    return out

for name,a in chans.items():
    bits=bits_of(a,0)
    by=to_bytes(bits,True)
    rr=runs(by,10)
    if rr:
        print("  %s bit0 msb: %d runs>=10"%(name,len(rr)))
        for st,s in rr[:6]:
            print("     @%d %r"%(st,s[:80]))
