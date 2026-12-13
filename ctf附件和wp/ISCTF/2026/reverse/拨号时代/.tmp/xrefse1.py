import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
OBJDUMP = r'C:\Users\ASUS\Tools\llvm-mingw-20260908-ucrt-x86_64\bin\llvm-objdump.exe'
SO = r'.tmp\apk\lib\arm64-v8a\libdial.so'

r = subprocess.run([OBJDUMP, '-d', '--no-show-raw-insn', SO],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
txt = r.stdout
lines = txt.splitlines()
print('lines', len(lines))

# 找 adrp/add 指向 0x6f0d 的组合：adrp 提供页基址 0x6000，add #0xf0d
targets = {0x6f0d: 'D6SE1', 0x5478: 'envelope', 0x5481: 'pending',
           0x67b2: 'envelope2', 0x67bb: 'seal', 0x60d6: 'KEYTAB'}

cur = None
regs = {}
hits = []
for ln in lines:
    m = re.match(r'^([0-9a-f]+) <(.+)>:$', ln.strip())
    if m:
        cur = m.group(2)
        regs = {}
        continue
    m = re.match(r'^\s*([0-9a-f]+):\s+(\w+)\s*(.*)$', ln)
    if not m:
        continue
    addr, mn, ops = int(m.group(1), 16), m.group(2), m.group(3)
    if mn == 'adrp':
        mm = re.match(r'(\w+), (0x[0-9a-f]+)', ops)
        if mm:
            base = int(mm.group(2), 16) & ~0xfff
            regs[mm.group(1)] = base
    elif mn in ('add', 'ldr'):
        mm = re.match(r'(\w+), (\w+)(?:, (0x[0-9a-f]+|#0x[0-9a-f]+))?', ops)
        if mm:
            src = mm.group(2)
            if src in regs:
                off = 0
                if mm.group(3):
                    off = int(mm.group(3).lstrip('#'), 16)
                va = regs[src] + off
                if va in targets:
                    hits.append((hex(addr), cur, mn, ops.strip(), targets[va]))

print('=== xrefs ===')
for h in hits:
    print('%-12s %-32s %-4s %-40s %s' % h)
