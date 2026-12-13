import sys, os, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import nbt, scan_region

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\cb_components.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

SAVE = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF"
REG = os.path.join(SAVE, "dimensions", "minecraft", "overworld", "region")

def find_ces(node, out, path=""):
    if isinstance(node, dict):
        if "components" in node and isinstance(node["components"], dict):
            out.append((path, node))
        for k, v in node.items():
            find_ces(v, out, path + "/" + str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            find_ces(v, out, path + f"[{i}]")

allc = []
nchunks = 0
for fn in sorted(os.listdir(REG)):
    if not fn.endswith(".mca"): continue
    p = os.path.join(REG, fn)
    for cx, cz, raw in scan_region.chunks(p):
        nchunks += 1
        try:
            r = scan_region.nbt_reader_from_raw(raw)
            root = nbt.read_payload(r, nbt.TAG_COMPOUND)
        except Exception as e:
            continue
        found = []
        find_ces(root, found)
        for path, node in found:
            allc.append((fn, cx, cz, path, node))

P("chunks:", nchunks, " nodes with components:", len(allc))
P("=" * 70)
for fn, cx, cz, path, node in allc:
    comp = node.get("components")
    cid = node.get("id")
    pos = (node.get("x"), node.get("y"), node.get("z"))
    P(f"{fn} chunk({cx},{cz}) id={cid} pos={pos} path={path}")
    P(f"   components = {json.dumps(comp, ensure_ascii=False, default=str)}")
    if "Command" in node:
        P(f"   Command = {node['Command']!r}")

# 顺便列出 overworld/data 目录
P("\n" + "=" * 70)
P("overworld/data listing:")
d = os.path.join(SAVE, "dimensions", "minecraft", "overworld", "data")
if os.path.isdir(d):
    for root, dirs, files in os.walk(d):
        for f in files:
            fp = os.path.join(root, f)
            P("  ", os.path.relpath(fp, SAVE), os.path.getsize(fp))
else:
    P("  (missing)")
OUT.close()
