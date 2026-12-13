import sys, os, json, gzip, glob
sys.path.insert(0, r'D:\桌面\笔记\src\isctf\misc\minecraft')
import nbt
import scan_region as SR

base = r'D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF'
regions = glob.glob(os.path.join(base, 'dimensions', 'minecraft', '*', 'region', '*.mca'))

out = []

def walk(tag, path, cb):
    if isinstance(tag, dict):
        cb(tag, path)
        for k, v in tag.items():
            walk(v, path + '/' + str(k), cb)
    elif isinstance(tag, list):
        for i, v in enumerate(tag):
            walk(v, path + '/[%d]' % i, cb)

KEYS = ('front_text', 'back_text', 'Text1', 'Text2', 'Text3', 'Text4', 'Book', 'pages', 'Messages', 'BlockEntityTag')

def cb(d, path):
    for k in KEYS:
        if k in d:
            out.append((path, k, repr(d[k])[:400]))

for rp in regions:
    fname = os.path.basename(rp)
    for cx, cz, raw in SR.chunks(rp):
        try:
            r = SR.nbt_reader_from_raw(raw)
            root = nbt.read_payload(r, nbt.TAG_Compound)
        except Exception as e:
            continue
        found = []
        walk(root, '', lambda d, p: found.append((p, d)))
        for p, d in found:
            for k in KEYS:
                if isinstance(d, dict) and k in d:
                    out.append((fname + ' [%d,%d]' % (cx, cz) + p, k, repr(d[k])[:500]))

print('records', len(out))
with open(r'D:\桌面\笔记\src\isctf\misc\minecraft\blockentities.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
for o in out[:60]:
    print(o)
