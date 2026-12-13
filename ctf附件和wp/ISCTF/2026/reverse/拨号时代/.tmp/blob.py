"""重建 libdial.so 初始化器 0x14c6c 生成的 mmap 巨块（Lua 源码），提取 patch_context/open_record。"""
import struct
import sys

sys.stdout.reconfigure(encoding='utf-8')

SO = r'.tmp\apk\lib\arm64-v8a\libdial.so'
d = open(SO, 'rb').read()

e_shoff = struct.unpack_from('<Q', d, 0x28)[0]
e_shentsize = struct.unpack_from('<H', d, 0x3a)[0]
e_shnum = struct.unpack_from('<H', d, 0x3c)[0]
e_shstrndx = struct.unpack_from('<H', d, 0x3e)[0]

secs = []
for i in range(e_shnum):
    o = e_shoff + i * e_shentsize
    name, typ, flags, addr, off, size, link, info, align, entsize = \
        struct.unpack_from('<IIQQQQIIQQ', d, o)
    secs.append(dict(name=name, typ=typ, flags=flags, addr=addr, off=off,
                     size=size, link=link, info=info, entsize=entsize))

shstr = secs[e_shstrndx]
def sname(n):
    s = d[shstr['off'] + n:]
    return s[:s.index(b'\0')].decode()

for s in secs:
    s['sname'] = sname(s['name'])
    print('% -18s type=%2d addr=%#x off=%#x size=%#x entsize=%#x link=%d'
          % (s['sname'], s['typ'], s['addr'], s['off'], s['size'], s['entsize'], s['link']))

def v2o(va):
    for s in secs:
        if s['typ'] != 8 and s['addr'] and s['addr'] <= va < s['addr'] + s['size']:
            return s['off'] + (va - s['addr'])
    return None

REL = [s for s in secs if s['sname'] in ('.rela.dyn', '.rela.plt')]
print('\nrela sections:', [(s['sname'], s['size']) for s in REL])

relocs = {}
for s in REL:
    n = s['size'] // 24
    for i in range(n):
        o = s['off'] + i * 24
        r_off, r_info, r_add = struct.unpack_from('<QQq', d, o)
        typ = r_info & 0xffffffff
        sym = r_info >> 32
        relocs[r_off] = (typ, sym, r_add)
print('total relocs:', len(relocs))

# .data.rel.ro 里的 8 个指针
base = 0x48d98
ptrs = []
for i in range(8):
    va = base + i * 8
    o = v2o(va)
    raw = struct.unpack_from('<Q', d, o)[0]
    rel = relocs.get(va)
    if rel and rel[0] == 1027:      # R_AARCH64_RELATIVE
        val = rel[2]
    else:
        val = raw
    ptrs.append(val)
    print('ptr[%d] @%#x raw=%#x rel=%s -> %#x' % (i, va, raw, rel, val))

def cstr(va):
    o = v2o(va)
    if o is None:
        return None
    s = d[o:]
    return s[:s.index(b'\0')]

print('\n--- 8 strings ---')
strs = []
for i, p in enumerate(ptrs):
    b = cstr(p)
    strs.append(b)
    print(i, hex(p), repr(b))
