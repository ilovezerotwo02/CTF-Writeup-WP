import aesgcm

# NIST GCM test case 1: AES-128, zero key, zero IV, empty PT/AAD
k = b'\0' * 16
iv = b'\0' * 12
c, t = aesgcm.gcm_encrypt(k, iv, b'', b'')
print('case1 tag', t.hex(), 'want 58e2fccefa7e3061367f1d57a4e7455a')

# case 2: 16 bytes of zeros plaintext
c, t = aesgcm.gcm_encrypt(k, iv, b'\0' * 16, b'')
print('case2 ct ', c.hex(), 'want 0388dace60b6a392f328c2b971b2fe78')
print('case2 tag', t.hex(), 'want ab6e47d42cec13bdf53a67b21257bddf')

# case 4 full
key = bytes.fromhex('feffe9928665731c6d6a8f9467308308feffe9928665731c6d6a8f9467308308')
iv = bytes.fromhex('cafebabefacedbaddecaf888')
pt = bytes.fromhex('d9313225f88406e5a55909c5aff5269a86a7a9531534f7da2e4c303d8a318a72'
                   '1c3c0c95956809532fcf0e2449a6b525b16aedf5aa0de657ba637b39')
aad = bytes.fromhex('feedfacedeadbeeffeedfacedeadbeefabaddad2')
c, t = aesgcm.gcm_encrypt(key, iv, pt, aad)
print('case4 ct ', c.hex())
print('case4 want 42831ec2217774244b7221b784d0d49ce3aa212f2c02a4e035c17e2329aca12e'
      '21d514b25466931c7d8f6a5aac84aa051ba30b396a0aac973d58e091')
print('case4 tag', t.hex(), 'want 76fc6eceba4e2f4b1b3c8bfe60a2e4c3')
