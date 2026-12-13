import re,hmac,hashlib,struct
from pathlib import Path
root=Path(r'D:\桌面\EREBOS\__triage_extract__\src\erebos')
d=(root/'loom').read_bytes(); c=[bytes.fromhex(x.decode()) for x in re.findall(rb'loom ledger / spool ([0-9a-f]{64})',d)]
v=(root/'vault.bin').read_bytes(); ct=v[24:24+struct.unpack('<I',v[20:24])[0]]; target=(root/'target.bin').read_bytes()
for i,k in enumerate(c):
 h=hmac.new(k,ct,hashlib.sha256).digest()
 print(i,h.hex(),h==target)
