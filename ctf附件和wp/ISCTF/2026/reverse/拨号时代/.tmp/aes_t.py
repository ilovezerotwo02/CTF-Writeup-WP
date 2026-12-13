import aesgcm

pt = bytes.fromhex('00112233445566778899aabbccddeeff')

# FIPS-197 C.1 AES-128
print('aes128', aesgcm.AES(bytes.fromhex('000102030405060708090a0b0c0d0e0f')).encrypt_block(pt).hex(),
      'expect 69c4e0d86a7b0430d8cdb78070b4c55a')
# FIPS-197 C.3 AES-256
print('aes256', aesgcm.AES(bytes(range(32))).encrypt_block(pt).hex(),
      'expect 8ea2b7ca516745bfeafc49904b496089')
