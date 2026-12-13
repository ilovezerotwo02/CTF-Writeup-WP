import json, hashlib
from Crypto.Cipher import AES

D = r'D:\桌面\信任链崩塌'
case = json.load(open(D + r'\src\attachments\case.json', encoding='utf-8'))
d = int(json.load(open(D+r'\work\d.json'))['d'], 16)
p_ = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
     0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)

def jdouble(P):
    X,Y,Z=P
    if Y==0 or Z==0: return (0,1,0)
    YY=Y*Y%p_; S=4*X*YY%p_; M=3*X*X%p_
    X3=(M*M-2*S)%p_
    return (X3,(M*(S-X3)-8*YY*YY)%p_,2*Y*Z%p_)
def jadd(P,Q):
    if P[2]==0: return Q
    if Q[2]==0: return P
    X1,Y1,Z1=P;X2,Y2,Z2=Q
    Z1Z1=Z1*Z1%p_;Z2Z2=Z2*Z2%p_
    U1=X1*Z2Z2%p_;U2=X2*Z1Z1%p_
    S1=Y1*Z2*Z2Z2%p_;S2=Y2*Z1*Z1Z1%p_
    if U1==U2:
        if S1!=S2: return (0,1,0)
        return jdouble(P)
    H=(U2-U1)%p_;R=(S2-S1)%p_;HH=H*H%p_;HHH=H*HH%p_;V=U1*HH%p_
    X3=(R*R-HHH-2*V)%p_
    return (X3,(R*(V-X3)-S1*HHH)%p_,Z1*Z2*H%p_)
def mul(k,P):
    R=(0,1,0);P=(P[0],P[1],1)
    while k:
        if k&1: R=jadd(R,P)
        P=jdouble(P);k>>=1
    return R
def toaff(P):
    if P[2]==0: return None
    zi=pow(P[2],-1,p_);zi2=zi*zi%p_
    return (P[0]*zi2%p_,P[1]*zi2*zi%p_)

P = toaff(mul(d, G))
print('pub match:', P == (int(case['primary_public_key']['x'],16), int(case['primary_public_key']['y'],16)))

fc = case['fault_capsule']
ct = bytes.fromhex(fc['ciphertext_and_tag'])
nonce = bytes.fromhex(fc['nonce'])
aad = fc['aad'].encode()
tag, body = ct[-16:], ct[:-16]
dk = d.to_bytes(32, 'big')

found = None
for strap in range(65536):
    key = hashlib.sha256(b'QF18/fault-channel/v1' + dk + strap.to_bytes(2,'big')).digest()
    c = AES.new(key, AES.MODE_GCM, nonce=nonce)
    c.update(aad)
    try:
        pt = c.decrypt_and_verify(body, tag)
    except Exception:
        continue
    found = (strap, key, pt)
    print('strap', strap, 'key', key.hex())
    print('PT:', pt[:400])
    break

if not found:
    print('no strap matched')
else:
    json.dump({'strap': found[0], 'key': found[1].hex(), 'pt': found[2].hex()},
              open(D+r'\work\fault.json','w'), indent=1)
