import hashlib, hmac, struct
from pathlib import Path
root=Path(r'D:\桌面\EREBOS\__triage_extract__\src\erebos')
analysis=Path(r'D:\桌面\EREBOS\analysis')
target=(root/'target.bin').read_bytes()
vault=(root/'vault.bin').read_bytes()
blob=(analysis/'msg.bin').read_bytes()
D=target
assert D.hex()=='a2eed8873a159a9c1a39b0503668a59093934838aa04adc50d513e82322dae7a'
msg=vault[24:24+struct.unpack('<I',vault[20:24])[0]]
key=b'LOOM/mac/v1'+blob[:32]+blob[32:64]+b'0'*64
H=hmac.new(key,msg,hashlib.sha256).digest()
print('D',D.hex())
print('H',H.hex())
ct=vault[24:24+struct.unpack('<I',vault[20:24])[0]]
print('ct',ct.hex())

def rotl(x,n): return ((x<<n)|(x>>(32-n)))&0xffffffff
def qr(x,a,b,c,d):
    x[a]=(x[a]+x[b])&0xffffffff; x[d]^=x[a]; x[d]=rotl(x[d],16)
    x[c]=(x[c]+x[d])&0xffffffff; x[b]^=x[c]; x[b]=rotl(x[b],12)
    x[a]=(x[a]+x[b])&0xffffffff; x[d]^=x[a]; x[d]=rotl(x[d],8)
    x[c]=(x[c]+x[d])&0xffffffff; x[b]^=x[c]; x[b]=rotl(x[b],7)
def block(key,counter,nonce):
    st=list(struct.unpack('<4I',b'expand 32-byte k')+struct.unpack('<8I',key)+(counter,)+struct.unpack('<3I',nonce))
    x=st[:]
    for _ in range(10):
        qr(x,0,4,8,12); qr(x,1,5,9,13); qr(x,2,6,10,14); qr(x,3,7,11,15)
        qr(x,0,5,10,15); qr(x,1,6,11,12); qr(x,2,7,8,13); qr(x,3,4,9,14)
    return struct.pack('<16I',*((a+b)&0xffffffff for a,b in zip(x,st)))
ks=b''.join(block(H,i,vault[8:20]) for i in range((len(ct)+63)//64))
pt=bytes(a^b for a,b in zip(ct,ks))
print('PLAINTEXT',pt)
(analysis/'vault_plain.bin').write_bytes(pt)
