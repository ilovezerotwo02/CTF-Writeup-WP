import sys, os, json, glob
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import nbt, scan_region as S

ROOT = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF\dimensions\minecraft\overworld\region"
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\cb_full.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n")

def find_nodes(node, pred, path="/", acc=None):
    if acc is None: acc = []
    if isinstance(node, dict):
        if pred(node):
            acc.append((path, node))
        for k, v in node.items():
            find_nodes(v, pred, path + "/" + str(k), acc)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            find_nodes(v, pred, path + "[%d]" % i, acc)
    return acc

KEYS = {}
n = 0
allpaths = set()
for fp in sorted(glob.glob(os.path.join(ROOT, "*.mca"))):
    fn = os.path.basename(fp)
    for cx, cz, raw in S.chunks(fp):
        try:
            root = S.nbt_reader_from_raw(raw)
        except Exception:
            continue
        if not isinstance(root, dict):
            continue
        n += 1
        nodes = find_nodes(root, lambda d: isinstance(d.get("id"), str) and "command_block" in d.get("id"))
        for path, b in nodes:
            P("\n=== %s chunk[%d,%d] path=%s ===" % (fn, cx, cz, path))
            for k, v in b.items():
                KEYS[k] = KEYS.get(k, 0) + 1
                sv = str(v)
                if len(sv) > 3000: sv = sv[:3000] + "...TRUNC"
                P("  %-24s = %s" % (k, sv))

P("\n### chunks parsed:", n)
P("### command-block nodes:", sum(KEYS.values()) and "see key counts")
P("### key counts:", json.dumps(KEYS, ensure_ascii=False, indent=1))
OUT.close()
print("done")
