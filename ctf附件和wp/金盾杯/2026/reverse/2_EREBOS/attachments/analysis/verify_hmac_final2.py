import hashlib,hmac,struct
from pathlib import Path
root=Path(r'D:\桌面\EREBOS\__triage_extract__\src\erebos')
b=Path(r'D:\桌面\EREBOS\analysis\msg.bin').read_bytes()
t=(root/'target.bin').read_bytes(); v=(root/'vault.bin').read_bytes(); ct=v[24:77]
D=bytes.fromhex('a055da71bed7c28063895c5d13b7033f3a67efdfe52d3b322f09683f370c2a13')
key=b'LOOM/mac/v1'.ljust(64,b'\0')+D+t[:12]
print(len(key),key.hex())
for msg in [t+ct,t+v[24:],v[:77],t+ct+bytes(12)]:
 h=hmac.new(key,msg,hashlib.sha256).digest(); print(len(msg),h.hex())
