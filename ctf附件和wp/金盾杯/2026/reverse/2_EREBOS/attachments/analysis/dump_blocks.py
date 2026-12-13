import hashlib
from pathlib import Path
b=Path(r'D:\桌面\EREBOS\analysis\msg.bin').read_bytes()
for i in range(0,1600,32):
 print(i,b[i:i+32].hex())
