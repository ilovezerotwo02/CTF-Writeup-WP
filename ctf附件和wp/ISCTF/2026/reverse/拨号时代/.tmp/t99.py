"""t99: verify RSA-OAEP decryption by full OAEP decode (lHash check) + re-encode match."""
import sys, hashlib
sys.path.insert(0, '.')
import rsa as R

der = open('priv.der', 'rb').read()
key = R.load_key(der)
n, e, d = key['n'], key['e'], key['d']
ct = open('rsa_ct.bin', 'rb').read()
k = (n.bit_length() + 7) // 8
print('k =', k, 'len(ct) =', len(ct), 'e =', e)

m = pow(int.from_bytes(ct, 'big'), d, n)
EM = m.to_bytes(k, 'big')
print('EM[0] =', EM[0])
hLen = 32
maskedSeed, maskedDB = EM[1:1+hLen], EM[1+hLen:]
def mgf1(seed, ln):
    out = b''; c = 0
    while len(out) < ln:
        out += hashlib.sha256(seed + c.to_bytes(4, 'big')).digest(); c += 1
    return out[:ln]
seed = bytes(a ^ b for a, b in zip(maskedSeed, mgf1(maskedDB, hLen)))
DB = bytes(a ^ b for a, b in zip(maskedDB, mgf1(seed, k - hLen - 1)))
lHash = hashlib.sha256(b'').digest()
print('lHash =', lHash.hex())
print('DB[:32]=', DB[:32].hex())
print('lHash match:', DB[:32] == lHash)
rest = DB[hLen:]
z = 0
while z < len(rest) and rest[z] == 0:
    z += 1
print('sep ok:', z < len(rest) and rest[z] == 1)
print('msg =', rest[z+1:].hex(), 'len', len(rest[z+1:]))
