import struct,hashlib
from pathlib import Path
K=[int(x,16) for x in '428a2f98 71374491 b5c0fbcf e9b5dba5 3956c25b 59f111f1 923f82a4 ab1c5ed5 d807aa98 12835b01 243185be 550c7dc3 72be5d74 80deb1fe 9bdc06a7 c19bf174 e49b69c1 efbe4786 0fc19dc6 240ca1cc 2de92c6f 4a7484aa 5cb0a9dc 76f988da 983e5152 a831c66d b00327c8 bf597fc7 c6e00bf3 d5a79147 06ca6351 14292967 27b70a85 2e1b2138 4d2c6dfc 53380d13 650a7354 766a0abb 81c2c92e 92722c85 a2bfe8a1 a81a664b c24b8b70 c76c51a3 d192e819 d6990624 f40e3585 106aa070 19a4c116 1e376c08 2748774c 34b0bcb5 391c0cb3 4ed8aa4a 5b9cca4f 682e6ff3 748f82ee 78a5636f 84c87814 8cc70208 90befffa a4506ceb bef9a3f7 c67178f2'.split()]
MASK=0xffffffff
def rr(x,n): return ((x>>n)|(x<<(32-n)))&MASK
def comp(h,w):
 w=list(w)
 for i in range(16,64):
  s0=rr(w[i-15],7)^rr(w[i-15],18)^(w[i-15]>>3); s1=rr(w[i-2],17)^rr(w[i-2],19)^(w[i-2]>>10)
  w.append((w[i-16]+s0+w[i-7]+s1)&MASK)
 for i in range(64):
  S1=rr(h[4],6)^rr(h[4],11)^rr(h[4],25); ch=(h[4]&h[5])^((h[4]^MASK)&h[6]); t1=(h[7]+S1+ch+K[i]+w[i])&MASK
  S0=rr(h[0],2)^rr(h[0],13)^rr(h[0],22); maj=(h[0]&h[1])^(h[0]&h[2])^(h[1]&h[2]); t2=(S0+maj)&MASK
  h=[(t1+t2)&MASK,h[0],h[1],h[2],(h[3]+t1)&MASK,h[4],h[5],h[6]]
 return h
def sha(data):
 h=[0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19]
 d=data+b'\x80'+b'\0'*((55-len(data))%64)+struct.pack('>Q',len(data)*8)
 for i in range(0,len(d),64): h=comp(h,struct.unpack('>16I',d[i:i+64]))
 return struct.pack('>8I',*h)
for d in [b'',b'abc',bytes(32),Path(r'D:\桌面\EREBOS\__triage_extract__\src\erebos\target.bin').read_bytes()]: print(sha(d).hex(),hashlib.sha256(d).hexdigest())
