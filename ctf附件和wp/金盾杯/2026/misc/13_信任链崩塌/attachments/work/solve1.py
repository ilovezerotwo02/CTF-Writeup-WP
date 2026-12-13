import json, hashlib, itertools, sys

D = r'D:\桌面\信任链崩塌\src\attachments'
case = json.load(open(D + r'\case.json', encoding='utf-8'))
rows = [json.loads(l) for l in open(D + r'\capture.jsonl', encoding='utf-8') if l.strip()]

p = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
n = int(case['n'], 16)
Gx = 0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798
Gy = 0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8

def inv(a, m): return pow(a, -1, m)

def add(P, Q):
    if P is None: return Q
    if Q is None: return P
    x1, y1 = P; x2, y2 = Q
    if x1 == x2 and (y1 + y2) % p == 0: return None
    if P == Q:
        l = (3*x1*x1) * inv(2*y1, p) % p
    else:
        l = (y2 - y1) * inv(x2 - x1, p) % p
    x3 = (l*l - x1 - x2) % p
    return (x3, (l*(x1-x3) - y1) % p)

def mul(k, P):
    R = None
    while k:
        if k & 1: R = add(R, P)
        P = add(P, P)
        k >>= 1
    return R

Q = (int(case['primary_public_key']['x'], 16), int(case['primary_public_key']['y'], 16))

def verify(r, s, h):
    if not (1 <= r < n and 1 <= s < n): return False
    w = inv(s, n)
    u1 = h * w % n; u2 = r * w % n
    X = add(mul(u1, (Gx, Gy)), mul(u2, Q))
    if X is None: return False
    return X[0] % n == r

def hashes(msg_bytes):
    return {
        'sha256': int.from_bytes(hashlib.sha256(msg_bytes).digest(), 'big'),
        'sha512-256': int.from_bytes(hashlib.sha256(msg_bytes).digest(), 'big'),
        'sha1': int.from_bytes(hashlib.sha1(msg_bytes).digest(), 'big'),
        'sha256-trunc': int.from_bytes(hashlib.sha256(msg_bytes).digest()[:32], 'big'),
        'double-sha256': int.from_bytes(hashlib.sha256(hashlib.sha256(msg_bytes).digest()).digest(), 'big'),
        'sha3-256': int.from_bytes(hashlib.sha3_256(msg_bytes).digest(), 'big'),
        'rawrecord': None,
    }

cands = {}
def check(msg):
    for k, h in hashes(msg).items():
        if h is None: continue
        ok = sum(1 for row in rows
                 if verify(int(row['r'], 16), int(row['s'], 16), h))
        if ok: cands[k] = ok
    return

for row in rows:
    check(row['message'].encode())

print('per-message hash scheme hits:', cands if cands else 'none')

# also try message with record_id etc
cands2 = {}
for row in rows:
    base = row['message']
    variants = [
        (base + row['record_id']).encode(),
        (row['record_id'] + base).encode(),
        (base + '|' + row['record_id']).encode(),
        json.dumps(row, separators=(',', ':'), sort_keys=True).encode(),
        base.replace('QF18', 'QF-18').encode(),
    ]
    for v in variants:
        for k, h in hashes(v).items():
            if h is None: continue
            ok = sum(1 for row in rows if verify(int(row['r'], 16), int(row['s'], 16), h))
            if ok: cands2.setdefault(k, 0); cands2[k] = max(cands2[k], ok)
print('variant hits:', cands2 if cands2 else 'none')
