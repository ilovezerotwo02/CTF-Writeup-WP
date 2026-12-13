import hashlib,hmac,struct
from pathlib import Path
b=Path(r'D:\桌面\EREBOS\analysis\msg.bin').read_bytes()
t=Path(r'D:\桌面\EREBOS\__triage_extract__\src\erebos\target.bin').read_bytes()
D=bytes.fromhex('a055da71bed7c28063895c5d13b7033f3a67efdfe52d3b322f09683f370c2a13')
msg=b'LOOM/mac/v1\0'+D+t+bytes(32)
print(len(msg),hmac.new(b[:1088],msg,hashlib.sha256).hexdigest())
print('expected 8662c7329445bb5f22d4537643ac1949cff3064da3f3acdb5078562625257bf9')
