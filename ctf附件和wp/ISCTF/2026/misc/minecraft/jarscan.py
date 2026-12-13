import zipfile, re, sys, json, os
base = r'D:\桌面\笔记\src\isctf\misc\minecraft'
jar = os.path.join(base, 'versions', 'ISCTF', 'ISCTF.jar')
pats = [b'ISCTF', b'isctf', b'flag{', b'FLAG{', b'Part 2', b'Part2', b'part2', b'ctf{']
hits = []
z = zipfile.ZipFile(jar)
names = z.namelist()
print('entries', len(names))
# non-texture entries
other = [n for n in names if not n.startswith('assets/minecraft/textures/') and not n.endswith('/')]
print('non-texture entries', len(other))
for n in other[:400]:
    print('  ', n, z.getinfo(n).file_size)
print('--- scanning bytes for patterns')
for n in names:
    if n.endswith('/'):
        continue
    try:
        data = z.read(n)
    except Exception as e:
        continue
    for p in pats:
        if p in data:
            hits.append((n, p.decode(), data.count(p)))
            break
for h in hits:
    print(h)
print('total hits', len(hits))
