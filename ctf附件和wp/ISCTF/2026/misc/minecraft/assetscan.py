import zipfile, sys, json, zlib, io

zp = r'E:\BaiduNetdiskDownload\ISCTF.zip'
z = zipfile.ZipFile(zp)
idx = json.loads(z.read('.minecraft/assets/indexes/34.json'))['objects']
rev = {}
for k, v in idx.items():
    rev.setdefault(v['hash'], []).append(k)

targets = [b'ISCTF', b'isctf', b'PART 2', b'Part 2', b'part 2', b'Part2', b'flag{', b'FLAG{']
hits = []
n = 0
for info in z.infolist():
    fn = info.filename
    if not fn.startswith('.minecraft/assets/objects/') or fn.endswith('/'):
        continue
    n += 1
    data = z.read(fn)
    h = fn.rsplit('/', 1)[-1]
    names = rev.get(h, ['?'])
    for t in targets:
        if t in data:
            hits.append((fn, names, t.decode(), data.count(t)))
            break
print('scanned objects:', n)
print('hits:', len(hits))
for h in hits:
    print(h)
