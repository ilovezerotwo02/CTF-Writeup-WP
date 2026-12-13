import struct
from pathlib import Path
b=Path(r'D:\桌面\EREBOS\analysis\state_zero.bin').read_bytes()
base=0x4080c0
print(b[:16].hex(),b[-16:].hex())
for name,addr,size in [('mix',0x408020-base,0x40),('bytes',0x954c0,32),('seeds',0x954d0,32),('coeff',0x95550,0x440),('data0',0x107f80,256),('data1',0x108080,12)]:
 off=addr; print(name,hex(base+off),b[off:off+size].hex())
print('LEN',len(b),hex(len(b)))
