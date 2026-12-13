import hashlib
from pathlib import Path
b=Path(r'D:\桌面\EREBOS\analysis\msg.bin').read_bytes(); t=bytes.fromhex('a055da71bed7c28063895c5d13b7033f3a67efdfe52d3b322f09683f370c2a13')
# try hash of chunks and combinations around target position
for i in range(0,1600,32):
 for j in range(i+32,1601,32):
  x=b[i:j]
  if hashlib.sha256(x).digest()==t: print('MATCH',i,j)
print('done')
