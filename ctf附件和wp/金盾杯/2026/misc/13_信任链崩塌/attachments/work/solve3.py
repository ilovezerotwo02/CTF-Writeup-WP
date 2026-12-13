import json, hashlib, re, itertools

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
    YY = Y*Y % p; S = 4*X*YY % p; M = 3*X*X % p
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
    HH = H*H % p; HHH = H*HH % p; V = U1*HH % p
    X3 = (R*R - HHH - 2*V) % p
    Y3 = (R*(V - X3) - S1*HHH) % p
    Z3 = Z1*Z2*H % p
    return (X3, Y3, Z3)

def toaff(P):
    if P[2] == 0: return None
    zi = pow(P[2], -1, p); zi2 = zi*zi % p
    return (P[0]*zi2 % p, P[1]*zi2*zi % p)

def mul(k, P):
    R = (0, 1, 0); P = (P[0], P[1], 1)
    while k:
        if k & 1: R = jadd(R, P)
        P = jdouble(P); k >>= 1
    return R

Q = (int(case['primary_public_key']['x'], 16), int(case['primary_public_key']['y'], 16))

def verify(r, s, h):
    if not (1 <= r < n and 1 <= s < n): return False
    w = pow(s, -1, n)
    X = toaff(jadd(mul(h*w % n, G), mul(r*w % n, Q)))
    if X is None: return False
    return X[0] % n == r

HASH = {
 'sha256': lambda b: hashlib.sha256(b).digest(),
 'sha1': lambda b: hashlib.sha1(b).digest(),
 'sha3_256': lambda b: hashlib.sha3_256(b).digest(),
 'dsha': lambda b: hashlib.sha256(hashlib.sha256(b).digest()).digest(),
 'sha512': lambda b: hashlib.sha512(b).digest(),
 'blake2b': lambda b: hashlib.blake2b(b, digest_size=32).digest(),
 'blake2s': lambda b: hashlib.blake2s(b).digest(),
}

def transforms(row):
    m = row['message']
    parts = dict()
    for seg in m.split('|'):
        if '=' in seg:
            k, v = seg.split('=', 1)
            parts[k] = v
    frame = parts.get('frame', ''); tele = parts.get('telemetry', '')
    tick = str(row['tick'])
    yield 'raw', m.encode()
    yield 'raw_tick', (m + '|tick=' + tick).encode()
    yield 'tick_raw', ('tick=' + tick + '|' + m).encode()
    yield 'frame', frame.encode()
    yield 'framehex', bytes.fromhex(frame)
    yield 'tele', tele.encode()
    yield 'telehex', bytes.fromhex(tele)
    yield 'frame_tele', (frame + tele).encode()
    yield 'frame_tele_bytes', bytes.fromhex(frame) + bytes.fromhex(tele)
    yield 'msgfmt', ('QF18|frame=%s|telemetry=%s|tick=%s' % (frame, tele, tick)).encode()
    yield 'json_sorted', json.dumps(row, sort_keys=True, separators=(',', ':')).encode()
    yield 'json_minus_sig', json.dumps({k: v for k, v in row.items() if k not in ('r', 's')},
                                       sort_keys=True, separators=(',', ':')).encode()
    yield 'rid_msg', (row['record_id'] + m).encode()
    yield 'msg_rid', (m + row['record_id']).encode()
    yield 'colon', ('%s:%s' % (frame, tele)).encode()
    yield 'space', ('%s %s' % (frame, tele)).encode()

results = {}
for ti in range(16):
    pass

cnt = {}
for row in rows:
    for tname, data in transforms(row):
        for hname, fn in HASH.items():
            dg = fn(data)
            for cut, h in (('full', int.from_bytes(dg, 'big')), ('lo32', int.from_bytes(dg[:32], 'big'))):
                if verify(int(row['r'], 16), int(row['s'], 16), h):
                    key = (tname, hname, cut)
                    cnt[key] = cnt.get(key, 0) + 1
print(sorted(cnt.items(), key=lambda kv: -kv[1])[:20] or 'none')
