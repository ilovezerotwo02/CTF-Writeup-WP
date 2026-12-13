import aesgcm

k = b'\0' * 16
iv = b'\0' * 12

# NIST case 3: AES-128, 64-byte plaintext, no AAD
pt = bytes.fromhex('00000000000000000000000000000000'
                   '00000000000000000000000000000000'
                   '00000000000000000000000000000000'
                   '00000000000000000000000000000000')
c, t = aesgcm.gcm_encrypt(k, iv, pt[:60], b'')
print('case3 ct ', c.hex())
print('case3 want 42831ec2217774244b7221b784d0d49ce3aa212f2c02a4e035c17e2329aca12e'
      '21d514b25466931c7d8f6a5aac84aa051ba30b396a0aac973d58e091')
print('case3 tag', t.hex(), 'want 5bc94fbc3221a5db94fae95ae7121a47')

# raw keystream check: E(IV||2) with AES-128 zero key
a = aesgcm.AES(k)
print('E(iv||1)', a.encrypt_block(iv + b'\x00\x00\x00\x01').hex())
print('E(iv||2)', a.encrypt_block(iv + b'\x00\x00\x00\x02').hex())
print('E(0)    ', a.encrypt_block(b'\0' * 16).hex(), '=> H expect 66e94bd4ef8a2c3b884cfa59ca342b2e')
