import hashlib
import hmac
import zipfile

from gatetest import gate

z = zipfile.ZipFile('../拨号时代.apk')
dex = z.read('classes.dex')
sig = z.read('assets/classes.sig')
dexsha = hashlib.sha256(dex).digest()
g = gate(bytes(16), bytes(32), bytes(32), bytes(16), bytes(32))
mac = hmac.new(g, b'D6CODE' + dexsha, hashlib.sha256).digest()
print('dex sha256  =', dexsha.hex())
print('gate        =', g.hex())
print('hmac        =', mac.hex())
print('classes.sig =', sig.hex())
print('RESULT:', 'MATCH ✔ gate 算法正确' if mac == sig else 'MISMATCH')
