import struct
from pathlib import Path
b=Path(r'D:\桌面\EREBOS\analysis\state_zero.bin').read_bytes()
base=0x4080c0
mix=struct.unpack('<16I',b[0x408020-base:0x408060-base])
print('counter final expected',hex(0x9572b9c6),'dump C',hex(struct.unpack('<I',b[0x108084:0x108088])[0]))
s=[struct.unpack('<8I',b[0x954d0+i*32:0x954d0+(i+1)*32]) for i in range(8)]
A=struct.unpack('<I',b[0x108080:0x108084])[0]
C=struct.unpack('<I',b[0x108084:0x108088])[0]
B=struct.unpack('<I',b[0x108088:0x10808c])[0]
print('mix',mix); print('seeds',s); print('A',hex(A),'C',hex(C),'B',B)
# splitmix64(state): return (state+=gamma); z=state; z=(z^(z>>30))*...; ...
M=(1<<64)-1
G=0x9e3779b97f4a7c15
def nxt(st):
 st=(st+G)&M; z=st; z=((z^(z>>30))*0xbf58476d1ce4e5b9)&M; z=((z^(z>>27))*0x94d049bb133111eb)&M; return st,z^(z>>31)
st=0
for i in range(32):
 st,z=nxt(st)
 low=C; high=(C>>25)|(st<<7)&0xffffffff
 C=((low^z)^high)&0xffffffff
 out=(z>>32)^C
 if i<4: print(i,hex(st),hex(z),hex(out),hex(C))
