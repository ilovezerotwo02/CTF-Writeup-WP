import struct, sys

D = open('ticket_bin/x86_64_libticket.so','rb').read()

# ---- Java-side inputs ----
resolve_accent = -12951775 & 0xffffffff
base_offset = 186106078
pack_tag = b'echo2.41'
seed = struct.pack('<I', resolve_accent) + struct.pack('<I', base_offset) + pack_tag
salt_ints = [291273235, 961244674]
salt = b''.join(struct.pack('<I', x) for x in salt_ints)
print('seed =', seed.hex())
print('salt =', salt.hex())

# ---- keystream reproduced from 0x2550 ----
KS = bytearray(0xba0)
k = 0x6b
for n in range((0xb9f - 1)//2 + 1):
    rax = 1 + 2*n
    ecx = 3 + 6*n
    i = rax - 1
    KS[i] = (seed[(ecx-3) & 14] + salt[(rax-1) & 6] + k - 0x11) & 0xff
    if rax != 0xb9f:
        KS[i+1] = (seed[ecx & 15] + salt[rax & 7] + k) & 0xff
    k = (k + 0x22) & 0xff

# ---- decode bytecode ----
enc = D[0x620:0x620+0xb80]
code = bytearray(0xba0)
for i in range(0xb80):
    code[i] = enc[i] ^ KS[i]
q = [0x4ac59a51836f640e, 0x407b308504125cda, 0x5ad5de629063771e]
extra = struct.pack('<QQQ', *q) + bytes([0xe1,0x6c,0x24,0x15,0x96,0x40,0x8b])
for j in range(31):
    code[0xb80+j] = KS[0xb80+j] ^ extra[j]
open('ticket_bin/code.bin','wb').write(code)

# ---- disassemble ----
NAMES = {1:'LOADI',2:'LOAD',3:'STORE',4:'MOV',5:'ADD',6:'XOR',7:'ROL',8:'ROR',9:'JMP',10:'JNZ',11:'HALT',12:'ROLV'}
perm = list(D[0x5d0:0x5f0])
target = D[0x600:0x620]
const8 = D[0x5f0:0x5f8]
print('perm =', perm)
print('target =', target.hex())
print('const8 =', const8.hex())

pc = 0
out = []
while pc + 7 <= 0xba0:
    op, a, b = code[pc], code[pc+1], code[pc+2]
    imm = struct.unpack_from('<I', code, pc+3)[0]
    if op not in NAMES:
        out.append((pc, 'BAD', op, a, b, imm))
        break
    out.append((pc, NAMES[op], a, b, imm))
    if NAMES[op] == 'HALT':
        break
    pc += 7
print('instructions:', len(out))
for x in out[:80]:
    print(f'{x[0]:04x}: {x[1]:6s} a={x[2]:3d} b={x[3]:3d} imm=0x{x[4]:08x} ({x[4]})')
if len(out) > 80:
    print('...')
    for x in out[-20:]:
        print(f'{x[0]:04x}: {x[1]:6s} a={x[2]:3d} b={x[3]:3d} imm=0x{x[4]:08x} ({x[4]})')
