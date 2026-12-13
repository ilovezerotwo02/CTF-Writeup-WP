import struct

p = 'apk/lib/arm64-v8a/libdial.so'
d = open(p, 'rb').read()
print('size', len(d))
e_shoff, = struct.unpack('<Q', d[0x28:0x30])
e_shentsize, e_shnum, e_shstrndx = struct.unpack('<HHH', d[0x3a:0x40])
print('shoff', hex(e_shoff), 'shentsize', e_shentsize, 'shnum', e_shnum, 'shstrndx', e_shstrndx)

secs = []
for i in range(e_shnum):
    b = d[e_shoff + i * e_shentsize: e_shoff + (i + 1) * e_shentsize]
    name, typ, flags, addr, off, size, link, info, align, entsize = struct.unpack('<IIQQQQIIQQ', b[:64])
    secs.append(dict(name=name, typ=typ, addr=addr, off=off, size=size, link=link, entsize=entsize, info=info))

strtab_off = secs[e_shstrndx]['off']


def nm(o):
    e = d.index(b'\0', strtab_off + o)
    return d[strtab_off + o:e].decode()


for i, s in enumerate(secs):
    s['nm'] = nm(s['name'])
    print('%2d %-18s typ=%2d addr=%#x off=%#x size=%#x link=%d entsize=%d' %
          (i, s['nm'], s['typ'], s['addr'], s['off'], s['size'], s['link'], s['entsize']))

# dynamic symbols
for s in secs:
    if s['typ'] == 11:  # DYNSYM
        st = secs[s['link']]
        str_off = st['off']
        n = s['size'] // 24
        print('dynsym count', n)
        for k in range(n):
            b = d[s['off'] + k * 24: s['off'] + (k + 1) * 24]
            nameoff, info, other, shndx, value, size = struct.unpack('<IBBHQQ', b)
            e = d.index(b'\0', str_off + nameoff)
            name = d[str_off + nameoff:e].decode('utf-8', 'replace')
            if name and (size or value):
                print('  %-40s val=%#x size=%#x shndx=%d info=%#x' % (name, value, size, shndx, info))
