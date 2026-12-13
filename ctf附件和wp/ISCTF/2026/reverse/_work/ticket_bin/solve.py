import struct
from collections import Counter

D = open('ticket_bin/x86_64_libticket.so','rb').read()
code = open('ticket_bin/code.bin','rb').read()
perm = list(D[0x5d0:0x5f0])
target = D[0x600:0x620]
const8 = D[0x5f0:0x5f8]

resolve_accent = -12951775 & 0xffffffff
base_offset = 186106078
seed = struct.pack('<I', resolve_accent) + struct.pack('<I', base_offset) + b'echo2.41'
salt = struct.pack('<II', 291273235, 961244674)

def rol32(v,n):
    n &= 31
    v &= 0xffffffff
    return ((v<<n)|(v>>(32-n))) & 0xffffffff if n else v
def ror32(v,n):
    n &= 31
    v &= 0xffffffff
    return ((v>>n)|(v<<(32-n))) & 0xffffffff if n else v

def run(x32):
    """x32: 32 bytes = permuted payload. returns final RAM[0:32]"""
    ram = bytearray(128)
    ram[0:32] = x32
    ram[0x40:0x48] = const8
    ram[0x50:0x58] = salt
    reg = [0]*8
    pc = 0
    steps = 0
    while True:
        steps += 1
        if steps > 100000: raise RuntimeError('VM loop runaway')
        op,a,b = code[pc], code[pc+1], code[pc+2]
        imm = struct.unpack_from('<I',code,pc+3)[0]
        nxt = pc+7
        if op==1: reg[a&7]=imm
        elif op==2: reg[a&7]=struct.unpack_from('<I',ram,b&0x7f)[0]
        elif op==3: struct.pack_into('<I',ram,a&0x7f,reg[b&7]&0xffffffff)
        elif op==4: reg[a&7]=reg[b&7]
        elif op==5: reg[a&7]=(reg[a&7]+reg[b&7])&0xffffffff
        elif op==6: reg[a&7]^=reg[b&7]
        elif op==7: reg[a&7]=rol32(reg[a&7],b)
        elif op==8: reg[a&7]=ror32(reg[a&7],b)
        elif op==9: nxt=imm
        elif op==10:
            if reg[a&7]!=0: nxt=imm
        elif op==11: break
        elif op==12: reg[a&7]=rol32(reg[a&7],b)^0x5a5a5a5a
        else: raise RuntimeError(f'bad opcode {op} at {pc:x}')
        pc=nxt
    return bytes(ram[0:32]), steps

# opcode census
ops=Counter()
pc=0
while pc+7<=len(code):
    op=code[pc]; ops[op]+=1
    if op==11: break
    pc+=7
print('opcode census:', {k:ops[k] for k in sorted(ops)})

def to_bits(b): return int.from_bytes(b,'little')
def from_bits(v): return v.to_bytes(32,'little')

c = to_bits(run(bytes(32))[0])
print('F(0) =', from_bits(c).hex())
# affine check with random vectors
import random
ok=True
for _ in range(5):
    a=bytes(random.randrange(256) for _ in range(32))
    b=bytes(random.randrange(256) for _ in range(32))
    fa=to_bits(run(a)[0]); fb=to_bits(run(b)[0]); fx=to_bits(run(bytes(x^y for x,y in zip(a,b)))[0])
    if fx != (fa^fb^c): ok=False
print('affine over GF(2):', ok)

# Build 256x256 matrix: column j = F(e_j) xor F(0)
cols=[]
for j in range(256):
    x=bytearray(32); x[j//8] |= 1<<(j%8)
    cols.append(to_bits(run(bytes(x))[0])^c)

rhs = to_bits(target)^c
# Gaussian elimination: solve sum_j m_j * cols[j] = rhs, with m_j bits of x
# represent each row equation as (mask_of_x_bits, rhs_bit)
rows=[]
for i in range(256):
    mask=0
    for j in range(256):
        if (cols[j]>>i)&1: mask |= 1<<j
    rows.append([mask, (rhs>>i)&1])
pivots={}
for r in range(256):
    # find a row with a new leading variable
    m,bb=rows[r]
    # reduce by existing pivots
    for p,pm in pivots.items():
        if (m>>p)&1:
            m ^= pm[0]; bb ^= pm[1]
    rows[r]=[m,bb]
    if m:
        p=(m & -m).bit_length()-1
        pivots[p]=(m,bb)
print('rank =',len(pivots))
x=0
for p in sorted(pivots):
    m,bb=pivots[p]
    # m has bit p set and only higher bits possibly set
    v=bb
    for q in range(p+1,256):
        if (m>>q)&1 and (x>>q)&1: v^=1
    if v: x |= 1<<p
sol=from_bits(x)
print('solution (permuted payload) =', sol.hex(), sol)

# verify
out,steps = run(sol)
print('final RAM =', out.hex(), 'matches target:', out==target, 'steps:',steps)

# invert permutation: ram[i] = payload[perm[i]]  => payload[perm[i]] = ram[i]
payload=bytearray(32)
for i,p in enumerate(perm): payload[p]=sol[i]
flag = b'ISCTF{'+payload+b'}'
print('PAYLOAD =',payload.decode('latin1'))
print('FLAG =',flag.decode('latin1'))
