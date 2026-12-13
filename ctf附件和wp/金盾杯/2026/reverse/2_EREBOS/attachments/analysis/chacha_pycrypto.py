import struct,hashlib
from pathlib import Path
from Crypto.Cipher import ChaCha20
root=Path(r'D:\桌面\EREBOS\__triage_extract__\src\erebos'); v=(root/'vault.bin').read_bytes(); ct=v[24:77]
key=bytes.fromhex('8662c7329445bb5f22d4537643ac1949cff3064da3f3acdb5078562625257bf9')
nonce=v[8:20]
for c in [0,1,77,1428519929,0x55257bf9]:
 try:
  p=ChaCha20.new(key=key,nonce=nonce).decrypt(ct)
  print(c,p)
 except Exception as e: print(e)
