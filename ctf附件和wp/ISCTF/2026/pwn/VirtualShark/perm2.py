import pickle, json, struct, base64, random, numpy as np

VS='/home/zerotwo/isctf4/vs/'
ch=pickle.load(open(VS+'_chunks.pkl','rb'))
start=ch[0]; bodies=ch[1]
st=json.loads(start)
order=st['order']; N=len(order)
target=[331,433,442,78,217,200,292,141,167,222,159,6]
print("N=%d order[:12]=%s"%(N,order[:12]))
print("match:", order[:12]==target)

magics=[b'ISCTF{',b'ISCTF',b'flag{',b'CTF{',b'PK\x03\x04',b'\x89PNG',b'%PDF',b'GIF89',b'\x1f\x8b\x08']

def scan(name, buf, extra=True):
    out=[]
    for m in magics:
        p=buf.find(m)
        if p>=0: out.append((m.decode('latin1'),p))
    pr=sum(1 for c in buf[:512] if 32<=c<127)/max(1,min(512,len(buf)))
    runs=[]
    cur=b''; stt=0
    for i,c in enumerate(buf):
        if 32<=c<127:
            if not cur: stt=i
            cur+=bytes([c])
        else:
            if len(cur)>=12: runs.append((stt,cur[:100]))
            cur=b''
    if cur and len(cur)>=12: runs.append((stt,cur[:100]))
    print("  %-22s len=%-5d printable512=%.2f magics=%s run12+=%d"%(name,len(buf),pr,out,len(runs)))
    for r in runs[:4]: print("       @%d %r"%r)
    return out, runs

print("\n=== 1. order as packed ints ===")
scan('u16 LE', struct.pack('<%dH'%N, *order))
scan('u16 BE', struct.pack('>%dH'%N, *order))
scan('u8 low', bytes(o&0xff for o in order))
scan('u8 high', bytes(o>>8 for o in order))
scan('ascii join', (','.join(map(str,order))).encode())
scan('hex join', (''.join('%04x'%o for o in order)).encode())

print("\n=== 2. order as Lehmer code (factorial base) ===")
def lehmer(p):
    n=len(p); tree=[0]*(n+2); code=[]
    def add(i):
        i+=1
        while i<=n: tree[i]+=1; i+=i&-i
    def q(i):
        s=0
        while i>0: s+=tree[i]; i-=i&-i
        return s
    for x in reversed(p):
        code.append(q(x)); add(x)
    return code[::-1]
lc=lehmer(order)
print("  lehmer[:12]=%s  max=%d  sum=%d"%(lc[:12],max(lc),sum(lc)))
scan('lehmer digits u16LE', struct.pack('<%dH'%N, *lc))
scan('lehmer digits u16BE', struct.pack('>%dH'%N, *lc))
scan('lehmer u8', bytes(min(o,255) for o in lc))
# big integer rank
import math
rank=0
for i,c in enumerate(lc):
    if c: rank += c*math.factorial(N-1-i)
rb_le = rank.to_bytes((rank.bit_length()+7)//8 or 1,'little')
rb_be = rank.to_bytes((rank.bit_length()+7)//8 or 1,'big')
print("  rank bits=%d bytes=%d"%(rank.bit_length(),len(rb_le)))
scan('rank LE', rb_le)
scan('rank BE', rb_be)
# also factorial-base digits as small ints directly
scan('lehmer digits u8', bytes(lc))
inv=[0]*N
for i,v in enumerate(order): inv[v]=i
print("\n=== 3. inverse permutation ===")
scan('inv u16LE', struct.pack('<%dH'%N, *inv))
scan('inv u8', bytes(o&0xff for o in inv))

print("\n=== 4. small blobs from protocol ===")
tok=b'8FKiEuddRX_06hBAziLRSA'
print("  token len=%d"%len(tok))
for pad in (0,1,2):
    try:
        d=base64.urlsafe_b64decode(tok+b'='*pad)
        print("    b64url pad=%d -> %d bytes %s"%(pad,len(d),d.hex()))
    except Exception as e:
        print("    pad=%d err %s"%(pad,e))
tid=bytes.fromhex('99b032f7b6a894cc')
print("  transfer_id =", tid.hex())
for nm,blob in [('token_raw',tok),('tid',tid)]:
    scan(nm, blob)
print("\n  chunk_size=%d delay_ms=%d"%(st['chunk_size'],st['delay_ms']))
print("  keys:", sorted(st.keys()))

print("\n=== 5. order XOR with small keystreams ===")
def ks_py(n):
    r=random.Random(0x51A7C3D1); return bytes(r.getrandbits(8) for _ in range(n))
def ks_np(n):
    rs=np.random.RandomState(0x51A7C3D1); return rs.bytes(n)
base=struct.pack('<%dH'%N,*order)
for nm,kf in [('py',ks_py),('np',ks_np)]:
    k=kf(len(base))
    x=bytes(a^b for a,b in zip(base,k))
    scan('u16LE xor '+nm, x)
    base2=struct.pack('>%dH'%N,*order)
    x2=bytes(a^b for a,b in zip(base2,k))
    scan('u16BE xor '+nm, x2)
