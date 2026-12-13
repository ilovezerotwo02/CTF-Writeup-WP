import aesgcm

print('mul 57*83 =', hex(aesgcm._mul(0x57, 0x83)), 'expect 0xc1')
print('mul 57*13 =', hex(aesgcm._mul(0x57, 0x13)), 'expect 0xfe')

a = aesgcm.AES(bytes.fromhex('000102030405060708090a0b0c0d0e0f'))
pt = bytes.fromhex('00112233445566778899aabbccddeeff')
s = [[pt[r + 4 * c] for r in range(4)] for c in range(4)]
a._ark(s, 0)
print('after ark0  ', [hex(s[c][r]) for c in range(4) for r in range(4)])
for c in range(4):
    for r in range(4):
        s[c][r] = aesgcm.SBOX[s[c][r]]
print('after sub   ', [hex(s[c][r]) for c in range(4) for r in range(4)])
print('expect       63 ca b7 04 09 53 d0 51 cd 60 e0 e7 ba 70 e1 8c')
for r in range(1, 4):
    t = [s[c][r] for c in range(4)]
    for c in range(4):
        s[c][r] = t[(c + r) % 4]
print('after shift ', [hex(s[c][r]) for c in range(4) for r in range(4)])
print('expect       63 53 e0 8c 09 60 e1 04 cd 70 b7 51 ba ca d0 e7')
print('rk1 words', [bytes(w).hex() for w in a.w[4:8]])
