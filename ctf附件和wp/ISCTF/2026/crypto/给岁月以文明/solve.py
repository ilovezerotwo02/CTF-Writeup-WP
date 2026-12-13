# 给岁月以文明 (ISCTF 2026 Crypto) - one-shot solver
# deps: pycryptodome, python-flint
import json, math, struct, csv, hashlib, zlib, os
import flint
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP, AES
from Crypto.Hash import SHA256

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '附件') + os.sep
J = lambda f: json.load(open(D + f, encoding='utf8'))
E = 65537

# ---------- 公钥汇总 ----------
N = {}
for f in ['keyring.json', 'stage2_keys.json', 'final_keys.json']:
    for k in J(f)['keys']:
        N[k['key_id']] = int(k['n'])
P = {}

def oaep_dec(kid, ct_hex):
    n = N[kid]; p = P[kid]; q = n // p
    d = pow(E, -1, (p - 1) * (q - 1))
    key = RSA.construct((n, E, d, p, q))
    return PKCS1_OAEP.new(key, hashAlgo=SHA256).decrypt(bytes.fromhex(ct_hex))

def gcm_dec(key, nonce, aad, blob):
    a = AES.new(key, AES.MODE_GCM, nonce=nonce); a.update(aad)
    return a.decrypt_and_verify(blob[:-16], blob[-16:])

# ---------- Step1: 历史密钥池共享素因子 ----------
ids = list(N)
for i in range(len(ids)):
    for j in range(i + 1, len(ids)):
        g = math.gcd(N[ids[i]], N[ids[j]])
        if g > 1:
            P[ids[i]] = P[ids[j]] = g
            print(f'[+] shared prime: {ids[i]} / {ids[j]}')

# ---------- Step2: bootstrap -> manifest ----------
K = oaep_dec('BS-RELAY-07', J('bootstrap.json')['ciphertext'])
m = J('manifest.json')
manifest = json.loads(gcm_dec(K, bytes.fromhex(m['nonce']), bytes.fromhex(m['aad']),
                              bytes.fromhex(m['ciphertext'])))
print('[+] manifest:', manifest)

# ---------- Step3: 签名遥测 RSA-CRT 故障 ----------
for line in open(D + 'telemetry.jsonl'):
    x = json.loads(line); n = N[x['key_ref']]
    s, h = int(x['response'], 16), int(x['digest'], 16)
    g = math.gcd((pow(s, E, n) - h) % n, n)
    if 1 < g < n:
        P[x['key_ref']] = g
        print(f"[+] CRT fault: {x['key_ref']} case={x['case_ref']} node={x['node']} tick={x['tick']}")

# ---------- Step4: 密封胶囊 -> ARCHIVE-31 的 p 高 256 位 || 低 64 位 ----------
cap = J('capsules.json')['capsules'][manifest['capsule_ref']]
leak = int.from_bytes(oaep_dec(cap['key_ref'], cap['ciphertext']), 'big')   # 320 bit
ph, pl = leak >> 64, leak & (2**64 - 1)

def polymul(a, b):
    r = [0] * (len(a) + len(b) - 1)
    for i, u in enumerate(a):
        for j, v in enumerate(b): r[i + j] += u * v
    return r

def coppersmith_linear(a, n, X, m=3, t=3):
    """small root of x + a = 0 mod p, p | n, p ~ n^0.5"""
    f = [a, 1]; polys = []; fp = [1]
    for i in range(m):
        polys.append([c * n ** (m - i) for c in fp]); fp = polymul(fp, f)
    for j in range(t):
        polys.append([0] * j + fp)
    dim = max(len(p) for p in polys)
    B = flint.fmpz_mat([[(p[i] if i < len(p) else 0) * X ** i for i in range(dim)] for p in polys]).lll()
    for r in range(B.nrows()):
        c = [int(B[r, i]) // X ** i for i in range(dim)]
        for root, _ in flint.fmpz_poly(c).roots():
            g = math.gcd(a + int(root), n)
            if 1 < g < n: return g

nA = N[manifest['final_key_ref']]
# p = ph*2^256 + x*2^64 + pl  ->  x + (ph*2^256+pl)*inv(2^64) = 0 mod p
a = (ph * 2**256 + pl) * pow(2**64, -1, nA) % nA
p = coppersmith_linear(a, nA, 2**192)
assert p and nA % p == 0
P[manifest['final_key_ref']] = p
print('[+] ARCHIVE-31 p =', p)

# ---------- Step5: seed -> key, 信标重组 archive.bin ----------
A = J('archive.json')
seed = oaep_dec(A['key_ref'], A['rsa_seed_ciphertext'])
salt = bytes.fromhex(A['salt'])
key = hashlib.sha256(seed + salt).digest()

raw = open(D + A['archive_file'], 'rb').read()
assert raw[:4] == b'BS3B'
cnt = struct.unpack('>H', raw[4:6])[0]; o = 6; frag = {}
for _ in range(cnt):
    idx = raw[o]; L = struct.unpack('>H', raw[o + 1:o + 3])[0]
    crc = raw[o + 3:o + 7]; body = raw[o + 7:o + 7 + L]; o += 7 + L
    assert zlib.crc32(body).to_bytes(4, 'big') == crc and body[0] == idx
    frag[idx] = body[1:]
rows = list(csv.DictReader(open(D + 'blue_shark_beacon.csv')))
order = [int(r['signal_code']) for r in sorted(rows, key=lambda r: int(r['station_order']))]
blob = b''.join(frag[i] for i in order)
pt = gcm_dec(key, bytes.fromhex(A['nonce']), bytes.fromhex(A['aad']), blob)
print(pt.decode())
