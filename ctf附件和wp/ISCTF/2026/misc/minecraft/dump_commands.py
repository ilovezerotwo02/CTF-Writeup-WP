import sys, os, re, json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scan_region as S
import nbt

BASE = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF"

def walk(node, out, path=''):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == 'Command' and isinstance(v, str):
                out.append(v)
            walk(v, out, path + '/' + k)
    elif isinstance(node, list):
        for it in node:
            walk(it, out, path)

def main():
    seen = set()
    results = []
    for f in sorted(S.glob.glob(os.path.join(BASE, 'dimensions', '**', 'region', '*.mca'), recursive=True)):
        for cx, cz, raw in S.chunks(f):
            try:
                r = S.nbt_reader_from_raw(raw)
                root = r
            except Exception as e:
                continue
            out = []
            walk(root, out)
            for c in out:
                key = c.strip()
                if key in seen:
                    continue
                seen.add(key)
                results.append({'file': os.path.basename(f), 'chunk': [cx, cz], 'cmd': c})
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'commands.json'), 'w', encoding='utf-8') as fh:
        json.dump(results, fh, indent=1, ensure_ascii=False)
    print('total unique commands:', len(results))

main()
