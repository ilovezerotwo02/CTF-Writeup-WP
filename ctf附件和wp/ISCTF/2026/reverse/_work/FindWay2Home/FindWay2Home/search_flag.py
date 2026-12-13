"""Search all valid maze walks whose first 40 cells decrypt CIPHER into a plausible flag."""
import struct, collections
from capstone import *

d = open('exlayer.dll','rb').read(); base=0x69640000
md = Cs(CS_ARCH_X86,CS_MODE_32)
tbl=[struct.unpack_from('<I',d,0x6460+4*i)[0] for i in range(300)]
def is_trap(i):
    t=tbl[i]; off=0x400+(t-base-0x1000)
    ins=list(md.disasm(d[off:off+0x40],t))
    jcc=[x for x in ins if x.mnemonic.startswith('j') and x.mnemonic!='jmp'][0]
    seq=' '.join(x.mnemonic for x in ins[:4])
    return (jcc.mnemonic=='je') or (jcc.mnemonic=='jb' and 'stc' in seq)
TRAP={i:is_trap(i) for i in range(300)}
GATE={51:1,202:2}; GATED={144:1,176:2}
GOAL=138; START=56
CIPHER=bytes.fromhex('4351b9a2b4777f702f2fe0da83a6baab7d31c3a9c0d8bd92e2859b4b1b62487d1e0c15edcbf3fb8d')
def idx2map(i): return (19-i%20,14-i//20)
def k_of(mx,my,i): return (mx*13+my*17+i*9+23)&255
def decrypt(path):
    return bytes(CIPHER[i]^k_of(*path[i%len(path)],i) for i in range(40))
def neigh(i):
    a,b=i%20,i//20
    for da,db in ((1,0),(-1,0),(0,1),(0,-1)):
        na,nb=a+da,b+db
        if 0<=na<20 and 0<=nb<15: yield na+20*nb
CHARSET=set(b'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_{}!@#$%^&*()-+=?')
def ok_char(i,c): return c in CHARSET

# DFS over first 40 cells; state (cell, prev, gates, path)
stack=[(START,None,0,(idx2map(START),))]
found=[]
seen=set()
while stack:
    cell,prev,gates,path=stack.pop()
    i=len(path)-1
    # current cell must be passable
    need=GATED.get(cell,0)
    if need and not (gates&need): continue
    if TRAP[cell] and not need: continue
    ng=gates|GATE.get(cell,0)
    ch=CIPHER[i]^k_of(*path[i],i)
    if not ok_char(i,ch): continue
    if cell==GOAL:
        pt=decrypt(path)
        if pt.startswith(b'ISCTF{') and pt.endswith(b'}'): found.append((path,pt))
        continue
    if i==39:
        # prefix of length 40 complete; check flag, then reachability to goal
        pt=decrypt(path)
        if not (pt.startswith(b'ISCTF{') and pt.endswith(b'}')): continue
        # BFS from current state to goal
        q=collections.deque([(cell,prev,ng)]); vis={(cell,prev,ng)}; reach=False
        while q:
            c,pv,g=q.popleft()
            if c==GOAL: reach=True; break
            for n in neigh(c):
                nd=GATED.get(n,0)
                if nd and not (g&nd): continue
                if TRAP[n] and not nd: continue
                st=(n,c,g|GATE.get(n,0))
                if st not in vis: vis.add(st); q.append(st)
        if reach: found.append((path,pt))
        continue
    key=(cell,prev,ng,i)
    if key in seen: continue
    seen.add(key)
    for n in neigh(cell):
        stack.append((n,cell,ng,path+(idx2map(n),)))
print('found',len(found),'seen',len(seen))
for p,pt in found[:30]:
    print(pt.decode('latin1'), '| len',len(p))
open('found_flags.txt','w').write('\n'.join(pt.decode('latin1') for p,pt in found))
