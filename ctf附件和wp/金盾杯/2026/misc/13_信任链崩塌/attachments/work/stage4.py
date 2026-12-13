import json, math, hashlib
from Crypto.Cipher import AES
from sympy import isprime

D = r'D:\桌面\信任链崩塌'
case = json.load(open(D + r'\src\attachments\case.json', encoding='utf-8'))
inner = json.load(open(D + r'\work\inner.json'))
rsa = case['rsa_bootloader']
N = int(rsa['n'], 16); e = rsa['e']; C = int(rsa['wrapped_key'], 16)
S_g = int(inner['signature_good'], 16); S_f = int(inner['signature_faulty'], 16)
p = math.gcd(abs(S_g - S_f), N)
q = N // p
print('p bits', p.bit_length(), 'q bits', q.bit_length(), 'p*q==N', p*q == N)
print('p prime', isprime(p), 'q prime', isprime(q))
phi = (p-1)*(q-1)
d = pow(e, -1, phi)
m = pow(C, d, N)
mb = m.to_bytes((m.bit_length()+7)//8, 'big')
print('wrapped_key plaintext:', mb)
json.dump({'p': hex(p), 'q': hex(q), 'm': hex(m), 'mb': mb.decode('latin1')},
          open(D+r'\work\rsa.json','w'), indent=1)
