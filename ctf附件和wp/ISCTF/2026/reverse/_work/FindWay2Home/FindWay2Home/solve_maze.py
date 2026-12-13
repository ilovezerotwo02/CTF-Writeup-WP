"""Solve FindWay2Home maze + CIPHER decryption (pure static reconstruction)."""
import struct, sys
from capstone import *

DLL = 'exlayer.dll'
d = open(DLL, 'rb').read()
base = 0x69640000
md = Cs(CS_ARCH_X86, CS_MODE_32)
tbl = [struct.unpack_from('<I', d, 0x6460 + 4*i)[0] for i in range(300)]

def classify(i, patched=None):
    """return ('trap'|'normal'|'gate1'|'gate2'|'goal'|'patched')"""
    if patched == i:
        return 'normal'
    t = tbl[i]
    off = 0x400 + (t - base - 0x1000)
    ins = list(md.disasm(d[off:off+0x40], t))
    jcc = [x for x in ins if x.mnemonic.startswith('j') and x.mnemonic != 'jmp'][0]
    seq = ' '.join(x.mnemonic for x in ins[:4])
    taken = (jcc.mnemonic == 'je') or (jcc.mnemonic == 'jb' and 'stc' in seq)
    ws = [x.op_str.replace(' ', '') for x in ins if x.mnemonic == 'mov' and '0x6964b0' in x.op_str]
    if taken:
        return 'trap'
    if any('0x6964b02c' in w for w in ws):
        return 'goal'
    if any('0x6964b280' in w for w in ws):
        return 'gate1'
    if any('0x6964b300' in w for w in ws):
        return 'gate2'
    return 'normal'

# gate1 patches table[144]; gate2 patches table[176]
GATE_TARGET = {51: 144, 202: 176}
GOAL = 138
START_IDX = 16 + 20*2          # (a=16,b=2) => map (3,12)
CIPHER = bytes.fromhex('4351b9a2b4777f702f2fe0da83a6baab7d31c3a9c0d8bd92e2859b4b1b62487d1e0c15edcbf3fb8d')
assert len(CIPHER) == 40

def idx2map(i): return (19 - i % 20, 14 - i // 20)
def map2idx(mx, my): return (19 - mx) + 20*(14 - my)

def k_of(mx, my, i): return (mx*13 + my*17 + i*9 + 23) & 255
def decrypt(path):
    out = bytearray()
    for i, c in enumerate(CIPHER):
        mx, my = path[i % len(path)]
        out.append(c ^ k_of(mx, my, i))
    return bytes(out)

PLAUSIBLE = set(range(32, 127))

def neighbors(i):
    a, b = i % 20, i // 20
    for da, db in ((1,0),(-1,0),(0,1),(0,-1)):
        na, nb = a+da, b+db
        if 0 <= na < 20 and 0 <= nb < 15:
            yield na + 20*nb

# DFS state: (cell, prev, gates_bitmask, path_tuple)
# gates bit0: table[144] patched; bit1: table[176] patched
start_state = (START_IDX, None, 0, (idx2map(START_IDX),))
stack = [start_state]
visited = set()
solutions = []
MAXSTEPS = 200000
steps = 0
while stack and steps < MAXSTEPS:
    steps += 1
    cell, prev, gates, path = stack.pop()
    # evaluate handler of the cell we just stepped on (the path's last element)
    i = len(path) - 1
    patched = None
    if gates & 1 and cell == 144: patched = 144
    if gates & 2 and cell == 176: patched = 176
    kind = classify(cell, patched)
    if kind == 'trap':
        continue
    ngates = gates
    if cell == 51: ngates |= 1        # patch table[144]
    if cell == 202: ngates |= 2       # patch table[176]
    # char constraint for this path position
    if i < len(CIPHER):
        mx, my = path[i]
        ch = CIPHER[i] ^ k_of(mx, my, i)
        if ch not in PLAUSIBLE:
            continue
    if kind == 'goal':
        pt = decrypt(path)
        if pt.startswith(b'ISCTF{') and pt.endswith(b'}'):
            solutions.append((path, pt))
            print('FOUND', pt, 'len(path)=', len(path), flush=True)
        continue
    key = (cell, prev, ngates)
    if key in visited:
        continue
    visited.add(key)
    for nb in neighbors(cell):
        if nb == cell: continue
        stack.append((nb, cell, ngates, path + (idx2map(nb),)))

print('steps', steps, 'visited', len(visited), 'solutions', len(solutions))
for path, pt in solutions[:5]:
    print('PATH', path)
    print('FLAG', pt.decode())
