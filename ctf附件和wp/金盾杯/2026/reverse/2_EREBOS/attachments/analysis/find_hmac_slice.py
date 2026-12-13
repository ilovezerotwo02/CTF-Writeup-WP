import hashlib,hmac
from pathlib import Path
m=Path(r'D:\桌面\EREBOS\analysis\msg.bin').read_bytes()
k=m[:32]
target='a055da71bed7c28063895c5d13b7033f3a67efdfe52d3b322f09683f370c2a13'
for start in range(0,1600,32):
 for end in range(start+32,1601,32):
  x=m[start:end]
  if hmac.new(k,x,hashlib.sha256).hexdigest()==target:
   print('HMAC MATCH',start,end)
  if hashlib.sha256(k+x).hexdigest()==target:
   print('SHA MATCH',start,end)
print('done')
