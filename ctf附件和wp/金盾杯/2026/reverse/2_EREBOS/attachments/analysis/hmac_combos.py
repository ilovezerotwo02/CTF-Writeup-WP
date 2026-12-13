import hashlib,hmac
from pathlib import Path
m=Path(r'D:\桌面\EREBOS\analysis\msg.bin').read_bytes()
k=m[:32]
for key in [bytes(1088), m, m[:32], m[:64], m[512:544]]:
 for msg in [m, m[:32], m[32:512], m[512:1568], m[32:], m[:1088], m[32:1088]]:
  for name,val in [('hmac',hmac.new(key,msg,hashlib.sha256).hexdigest()),('sha',hashlib.sha256(key+msg).hexdigest())]:
   if val=='a055da71bed7c28063895c5d13b7033f3a67efdfe52d3b322f09683f370c2a13': print('MATCH',name,len(key),len(msg))
print('done')
