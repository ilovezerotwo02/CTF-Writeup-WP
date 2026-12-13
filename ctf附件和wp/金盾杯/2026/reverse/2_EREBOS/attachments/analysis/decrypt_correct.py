import hashlib,hmac,struct
from pathlib import Path
root=Path(r'D:\桌面\EREBOS\__triage_extract__\src\erebos'); target=(root/'target.bin').read_bytes(); v=(root/'vault.bin').read_bytes(); ct=v[24:24+struct.unpack('<I',v[20:24])[0]]
b=Path(r'D:\桌面\EREBOS\analysis\msg.bin').read_bytes(); D=b[1088+0x440-0x440+0x40:1088+0x440-0x440+0x60] if False else bytes.fromhex('a055da71bed7c28063895c5d13b7033f3a67efdfe52d3b322f09683f370c2a13')
keys={
'D':D,'target':target,
'hmacDct':hmac.new(D,ct,hashlib.sha256).digest(),
'hmacDheader':hmac.new(D,v[:24],hashlib.sha256).digest(),
'hmacDfull':hmac.new(D,v,hashlib.sha256).digest(),
'shaDct':hashlib.sha256(D+ct).digest(),
'shaDfull':hashlib.sha256(D+v).digest(),
'shaencD':hashlib.sha256(b'LOOM/enc/v1'.ljust(64,b'\0')+D+target).digest(),
'zero_ticket_key':hashlib.sha256(b'LOOM/mac/v1'+bytes(32)+D+target).digest(),
'hmac_enc_correct':hmac.new(b'LOOM/enc/v1'.ljust(32,b'\0')+D+target+bytes(4),ct,hashlib.sha256).digest(),
'hmacencD':hmac.new(b'LOOM/enc/v1'.ljust(64,b'\0')+D+target,ct,hashlib.sha256).digest(),
}
def rotl(x,n):return ((x<<n)|(x>>(32-n)))&0xffffffff
def qr(x,a,b,c,d):
 x[a]=(x[a]+x[b])&0xffffffff;x[d]^=x[a];x[d]=rotl(x[d],16);x[c]=(x[c]+x[d])&0xffffffff;x[b]^=x[c];x[b]=rotl(x[b],12);x[a]=(x[a]+x[b])&0xffffffff;x[d]^=x[a];x[d]=rotl(x[d],8);x[c]=(x[c]+x[d])&0xffffffff;x[b]^=x[c];x[b]=rotl(x[b],7)
def blk(key,c):
 st=list(struct.unpack('<4I',b'expand 32-byte k')+struct.unpack('<8I',key)+(c,)+struct.unpack('<3I',v[8:20]));x=st[:]
 for _ in range(10):
  qr(x,0,4,8,12);qr(x,1,5,9,13);qr(x,2,6,10,14);qr(x,3,7,11,15);qr(x,0,5,10,15);qr(x,1,6,11,12);qr(x,2,7,8,13);qr(x,3,4,9,14)
 return struct.pack('<16I',*((a+b)&0xffffffff for a,b in zip(x,st)))
for n,k in keys.items():
 ks=b''.join(blk(k,77+i) for i in range((len(ct)+63)//64));p=bytes(a^b for a,b in zip(ct,ks));print(n,k.hex(),p)
