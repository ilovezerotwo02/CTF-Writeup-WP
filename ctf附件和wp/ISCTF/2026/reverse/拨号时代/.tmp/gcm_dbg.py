import aesgcm

key = bytes.fromhex('feffe9928665731c6d6a8f9467308308feffe9928665731c6d6a8f9467308308')
iv = bytes.fromhex('cafebabefacedbaddecaf888')
pt = bytes.fromhex('d9313225f88406e5a55909c5aff5269a86a7a9531534f7da2e4c303d8a318a72'
                   '1c3c0c95956809532fcf0e2449a6b525b16aedf5aa0de657ba637b39')
aad = bytes.fromhex('feedfacedeadbeeffeedfacedeadbeefabaddad2')
c, t = aesgcm.gcm_encrypt(key, iv, pt, aad)
print('ct  ', c.hex())
print('want 42831ec2217774244b7221b784d0d49ce3aa212f2c02a4e035c17e2329aca12e'
      '21d514b25466931c7d8f6a5aac84aa051ba30b396a0aac973d58e091')
print('tag ', t.hex(), 'want 76fc6eceba4e2f4b1b3c8bfe60a2e4c3')

# GHASH self-check with NIST vector: H = E(0), and known S for the empty/known case
H = int.from_bytes(aesgcm.AES(key).encrypt_block(b'\0' * 16), 'big')
print('H', hex(H))
# test gf mul: H * H via my function twice on same value should be consistent
m = aesgcm._ghash_mul(H, H)
m2 = aesgcm._ghash_mul(H, H)
print('H*H', hex(m), m == m2)
# commutativity
a = aesgcm._ghash_mul(0x1234, H)
b = aesgcm._ghash_mul(H, 0x1234)
print('commutative', a == b, hex(a), hex(b))
