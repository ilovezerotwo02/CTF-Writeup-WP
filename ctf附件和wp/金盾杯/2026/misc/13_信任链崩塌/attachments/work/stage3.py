import json, math
from sympy import factorint, isprime

D = r'D:\桌面\信任链崩塌'
case = json.load(open(D + r'\src\attachments\case.json', encoding='utf-8'))
inner = json.load(open(D + r'\work\inner.json'))
rsa = case['rsa_bootloader']
N = int(rsa['n'], 16); e = rsa['e']; C = int(rsa['wrapped_key'], 16)
m_hex, sg, sf = inner['message'], inner['signature_good'], inner['signature_faulty']
k = len(N.bit_length() and '')  # placeholder
nbits = N.bit_length()
print('N bits', nbits, 'sig hex len', len(sg), len(sf))
# RSA signature block size in bytes
blen = (nbits + 7)//8
print('block len', blen)
raw = bytes.fromhex(sg + sf)
print('total bytes', len(raw))

# g = gcd(sig_good^e - m, N) style
S_g = int(sg, 16); S_f = int(sf, 16)
print('sig_good bits', S_g.bit_length(), 'sig_faulty bits', S_f.bit_length())

# candidate: gcd(S_g - S_f, N)
g1 = math.gcd(abs(S_g - S_f), N)
print('gcd(diff)', g1)

g2 = math.gcd(pow(S_g, e, N) - pow(S_f, e, N) if False else 0, N)
# proper: gcd(S_g^e - m, N)
g3 = math.gcd((pow(S_g, e, N) - pow(S_f, e, N)) % N, N)
print('gcd(pow diff)', g3)

# try message as int of ascii
for name, val in (('ascii', int.from_bytes(m_hex.encode(), 'big')),
                  ('hexint', int(m_hex, 16)),
                  ('rev', int.from_bytes(bytes.fromhex(m_hex), 'little'))):
    gg = math.gcd((pow(S_g, e, N) - val) % N, N)
    print(name, 'val bits', val.bit_length(), 'gcd', gg if gg != 1 else 1, 'isN' , gg==N)
