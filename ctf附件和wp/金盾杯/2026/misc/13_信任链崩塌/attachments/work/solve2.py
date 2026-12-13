import json, hashlib, sys

D = r'D:\桌面\信任链崩塌\src\attachments'
case = json.load(open(D + r'\case.json', encoding='utf-8'))
rows = [json.loads(l) for l in open(D + r'\capture.jsonl', encoding='utf-8') if l.strip()]

p = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
n = int(case['n'], 16)
Gx = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
Gy = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8
G = (Gx, Gy)

def jdouble(P):
    X, Y, Z = P
    if Y == 0 or Z == 0: return (0, 1, 0)
    YY = Y*Y % p
    S = 4*X*YY % p
    M = 3*X*X % p
    X3 = (M*M - 2*S) % p
    Y3 = (M*(S - X3) - 8*YY*YY) % p
    Z3 = 2*Y*Z % p
    return (X3, Y3, Z3)

def jadd(P, Q):
    if P[2] == 0: return Q
    if Q[2] == 0: return P
    X1, Y1, Z1 = P; X2, Y2, Z2 = Q
    Z1Z1 = Z1*Z1 % p; Z2Z2 = Z2*Z2 % p
    U1 = X1*Z2Z2 % p; U2 = X2*Z1Z1 % p
    S1 = Y1*Z2*Z2Z2 % p; S2 = Y2*Z1*Z1Z1 % p
    if U1 == U2:
        if S1 != S2: return (0, 1, 0)
        return jdouble(P)
    H = (U2 - U1) % p; R = (S2 - S1) % p
    HH = H*H % p; HHH = H*HH % p
    V = U1*HH % p
    X3 = (R*R - HHH - 2*V) % p
    Y3 = (R*(V - X3) - S1*HHH) % p
    Z3 = Z1*Z2*H % p
    return (X3, Y3, Z3)

def toaff(P):
    if P[2] == 0: return None
    zi = pow(P[2], -1, p); zi2 = zi*zi % p
    return (P[0]*zi2 % p, P[1]*zi2*zi % p)

def mul(k, P):
    R = (0, 1, 0)
    P = (P[0], P[1], 1)
    while k:
        if k & 1: R = jadd(R, P)
        P = jdouble(P)
        k >>= 1
    return R

Q = (int(case['primary_public_key']['x'], 16), int(case['primary_public_key']['y'], 16))
Qj = mul(1, Q)

def verify(r, s, h):
    if not (1 <= r < n and 1 <= s < n): return False
    w = pow(s, -1, n)
    u1 = h*w % n; u2 = r*w % n
    X = toaff(jadd(mul(u1, G), mul(u2, Q)))
    if X is None: return False
    return X[0] % n == r

first = rows[0]
r0 = int(first['r'], 16); s0 = int(first['s'], 16)
msg = first['message'].encode()

cands = {
 'sha256': hashlib.sha256(msg).digest(),
 'sha1': hashlib.sha1(msg).digest(),
 'sha3': hashlib.sha3_256(msg).digest(),
 'dsha256': hashlib.sha256(hashlib.sha256(msg).digest()).digest(),
 'sha224': hashlib.sha224(msg).digest(),
 'sha384': hashlib.sha384(msg).digest(),
 'sha512': hashlib.sha512(msg).digest(),
 'ripemd': None,
}
hits = []
for k, dg in cands.items():
    if dg is None: continue
    for name, hv in (('full', int.from_bytes(dg, 'big')), ('trunc', int.from_bytes(dg[:32], 'big'))):
        if verify(r0, s0, hv):
            hits.append((k, name))
print('single-row hits:', hits)

if hits:
    for (k, name) in hits:
        dg = cands[k]
        hv = int.from_bytes(dg, 'big') if name == 'full' else int.from_bytes(dg[:32], 'big')
        cnt = sum(1 for row in rows if verify(int(row['r'], 16), int(row['s'], 16), hv))
        print(f'{k}/{name} -> verified {cnt}/{len(rows)}')
