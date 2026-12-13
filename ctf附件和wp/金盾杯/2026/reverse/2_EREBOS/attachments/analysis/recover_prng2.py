import struct
from pathlib import Path
b=Path(r'D:\桌面\EREBOS\analysis\state_zero.bin').read_bytes(); base=0x408000
def rd(a,n): return b[a-base:a-base+n]
C=struct.unpack('<I',rd(0x4080ac,4))[0]; A=struct.unpack('<I',rd(0x408080,4))[0]; B=struct.unpack('<I',rd(0x408084,4))[0]
M=(1<<64)-1; G=0x9e3779b97f4a7c15
def nxt(st):
 st=(st+G)&M; z=st; z=((z^(z>>30))*0xbf58476d1ce4e5b9)&M; z=((z^(z>>27))*0x94d049bb133111eb)&M; return st,z^(z>>31)
print('C',hex(C),'A',hex(A),'B',B)
print('seeds',rd(0x4080d0,256).hex())
print('mix',rd(0x408020,64).hex())
print('data',rd(0x510040,256).hex())
# splitmix state initial 0; seed sequence is 32-bit outputs, stored at state+0x10
st=0; vals=[]
for i in range(32):
 st,z=nxt(st); vals.append((z>>32)^((C>>25)|(st<<7)&0xffffffff))
print('seed_out',bytes(x&255 for x in vals).hex())
M=(1<<64)-1; G=0x9e3779b97f4a7c15
def nxt(st):
 st=(st+G)&M; z=st; z=((z^(z>>30))*0xbf58476d1ce4e5b9)&M; z=((z^(z>>27))*0x94d049bb133111eb)&M; return st,z^(z>>31)
st=0;c=0
for i in range(32):
 st,z=nxt(st); low=c; high=(c>>25)|(st<<7)&0xffffffff; c=((low^z)^high)&0xffffffff; out=(z>>32)^c
 if i<4: print(i,hex(st),hex(z),hex(out),hex(c))
