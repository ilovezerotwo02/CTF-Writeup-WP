import hashlib,hmac,struct
from pathlib import Path
root=Path(r'D:\桌面\EREBOS\__triage_extract__\src\erebos')
target=(root/'target.bin').read_bytes(); vault=(root/'vault.bin').read_bytes()
blob=Path(r'D:\桌面\EREBOS\analysis\msg.bin').read_bytes()
D=bytes.fromhex('a055da71bed7c28063895c5d13b7033f3a67efdfe52d3b322f09683f370c2a13')
ct=vault[24:24+struct.unpack('<I',vault[20:24])[0]]

def rotl(x,n): return ((x<<n)|(x>>(32-n)))&0xffffffff
def qr(x,a,b,c,d):
 x[a]=(x[a]+x[b])&0xffffffff; x[d]^=x[a]; x[d]=rotl(x[d],16)
 x[c]=(x[c]+x[d])&0xffffffff; x[b]^=x[c]; x[b]=rotl(x[b],12)
 x[a]=(x[a]+x[b])&0xffffffff; x[d]^=x[a]; x[d]=rotl(x[d],8)
 x[c]=(x[c]+x[d])&0xffffffff; x[b]^=x[c]; x[b]=rotl(x[b],7)
def block(key,counter,nonce):
 st=list(struct.unpack('<4I',b'expand 32-byte k')+struct.unpack('<8I',key)+(counter,)+struct.unpack('<3I',nonce)); x=st[:]
 for _ in range(10):
  qr(x,0,4,8,12);qr(x,1,5,9,13);qr(x,2,6,10,14);qr(x,3,7,11,15)
  qr(x,0,5,10,15);qr(x,1,6,11,12);qr(x,2,7,8,13);qr(x,3,4,9,14)
 return struct.pack('<16I',*((a+b)&0xffffffff for a,b in zip(x,st)))
def dec(key):
 ks=b''.join(block(key,i,vault[8:20]) for i in range((len(ct)+63)//64))
 return bytes(a^b for a,b in zip(ct,ks))
keys={
 'target':target,
 'sha_mac':hashlib.sha256(b'LOOM/mac/v1'.ljust(64,b'\0')+D+target).digest(),
 'sha_ticket':hashlib.sha256(target).digest(),
 'sha_state':hashlib.sha256(blob[:1088]).digest(),
 'hmac_ticket':hmac.new(target,D,hashlib.sha256).digest(),
 'hmac_sha_state_vault':hmac.new(hashlib.sha256(blob[:1088]).digest(),vault[:24+len(ct)],hashlib.sha256).digest(),
 'hmac_D_vault':hmac.new(D,vault[:24+len(ct)],hashlib.sha256).digest(),
 'hmac_macstate':hmac.new(blob[:1088],target,hashlib.sha256).digest(),
 'hmac_long':hmac.new(b'LOOM/mac/v1'+blob[:32]+blob[32:64]+b'0'*64,ct,hashlib.sha256).digest(),
 'hmac_correct':hmac.new(b'LOOM/mac/v1'.ljust(108,b'\0')+target+target,ct,hashlib.sha256).digest(),
}
for n,k in keys.items(): print(n,k.hex(),dec(k))
