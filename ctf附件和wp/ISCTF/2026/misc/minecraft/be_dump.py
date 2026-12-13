import sys, glob, os, json, collections
sys.path.insert(0, r'D:\桌面\笔记\src\isctf\misc\minecraft')
import scan_region as SR

base = r'D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF\dimensions\minecraft\overworld\region'
REC = []

def flat(v):
    if isinstance(v, dict):
        o = {}
        for k, val in v.items():
            if isinstance(val, (dict, list)):
                o[k] = flat(val)
            elif isinstance(val, bytes):
                o[k] = val.decode('utf-8', 'replace')
            else:
                o[k] = val
        return o
    if isinstance(v, list):
        return [flat(x) for x in v]
    if isinstance(v, bytes):
        return v.decode('utf-8', 'replace')
    return v

for rp in sorted(glob.glob(base + r'\*.mca')):
    fn = os.path.basename(rp)
    for cx, cz, raw in SR.chunks(rp):
        try:
            r = SR.nbt_reader_from_raw(raw)
        except Exception:
            continue
        for be in r.get('block_entities', []):
            REC.append(dict(file=fn, chunk=[cx, cz], be=flat(be)))

json.dump(REC, open(r'D:\桌面\笔记\src\isctf\misc\minecraft\be_all.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('block entities', len(REC))

def show(pred, title, limit=40):
    print('=' * 30, title)
    n = 0
    for e in REC:
        if pred(e['be']):
            n += 1
            if n <= limit:
                b = e['be']
                print(e['file'], e['chunk'], b.get('id'), 'at', b.get('x'), b.get('y'), b.get('z'))
                for k in ('components', 'front_text', 'back_text', 'Items', 'sherds', 'LootTable', 'server_data', 'config', 'shared_data'):
                    if k in b:
                        s = json.dumps(b[k], ensure_ascii=False)
                        print('   %s: %s' % (k, s[:900]))
    print('  total:', n)

show(lambda b: b.get('id') == 'minecraft:sign', 'SIGNS')
show(lambda b: b.get('id') in ('minecraft:chest', 'minecraft:barrel', 'minecraft:dispenser', 'minecraft:hopper', 'minecraft:furnace', 'minecraft:blast_furnace'), 'CONTAINERS')
show(lambda b: b.get('id') == 'minecraft:jukebox', 'JUKEBOX')
