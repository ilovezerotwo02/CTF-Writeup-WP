import hashlib,hmac
from pathlib import Path
m=Path(r'D:\桌面\EREBOS\analysis\msg.bin').read_bytes()
k=bytes(32)
print('HMAC(zero,msg)=',hmac.new(k,m,hashlib.sha256).hexdigest())
print('target expected a055...')
for i in range(0,len(m),32):
    print(i,m[i:i+32].hex())
