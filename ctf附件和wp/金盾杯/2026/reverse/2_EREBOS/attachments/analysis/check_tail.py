import struct
from pathlib import Path
b=Path(r'D:\桌面\EREBOS\analysis\state_zero.bin').read_bytes()
print('tail nonzero',[(hex(i),x) for i,x in enumerate(b[-256:],len(b)-256) if x][:20])
print('at 108080',b[0x108080:0x108090].hex())
print('at 108084',b[0x108084:0x10808c].hex())
