import sys, os, json, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import nbt, scan_region

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\weird.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n")

SAVE = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF"
DIM = os.path.join(SAVE, "dimensions", "minecraft", "overworld")

# ---------- 1) 所有 sign 的 front_text / back_text 全字段 ----------
def walk(node, path=()):
    if isinstance(node, dict):
        yield path, node
        for k, v in node.items():
            yield from walk(v, path + (k,))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk(v, path + (i,))

def text_of(msg):
    if not isinstance(msg, dict):
        return repr(msg)
    out = []
    if "text" in msg:
        out.append(str(msg["text"]))
    for e in msg.get("extra", []) or []:
        out.append(text_of(e))
    if "translate" in msg:
        out.append("<%s>" % msg["translate"])
    return "".join(out)

P("=== SIGNS: all faces ===")
seen = 0
for fn in sorted(os.listdir(os.path.join(DIM, "region"))):
    if not fn.endswith(".mca"):
        continue
    for cx, cz, raw in scan_region.chunks(os.path.join(DIM, "region", fn)):
        if raw is None:
            continue
        try:
            root = scan_region.nbt_reader_from_raw(raw)
        except Exception:
            continue
        for path, node in walk(root):
            if not isinstance(node, dict):
                continue
            nid = node.get("id")
            if not isinstance(nid, str) or "sign" not in nid:
                continue
            seen += 1
            pos = (node.get("x"), node.get("y"), node.get("z"))
            P("\n[%s] %s %s" % (fn, nid, pos))
            P("   keys:", sorted(node.keys()))
            for face in ("front_text", "back_text"):
                ft = node.get(face)
                if ft is None:
                    P("   %s: <none>" % face)
                    continue
                msgs = ft.get("messages", [])
                P("   %s: color=%r has_glowing=%r" % (face, ft.get("color"), ft.get("has_glowing_text")))
                for i, m in enumerate(msgs):
                    P("      line%d raw=%r  text=%r" % (i, m, text_of(m)))
P("\ntotal signs:", seen)

# ---------- 2) 全存档 NBT 字符串普查：找出不像 vanilla 的串 ----------
P("\n=== NON-VANILLA STRINGS (all NBT in save) ===")
strings = {}

def collect(v, where):
    if isinstance(v, str):
        strings.setdefault(v, set()).add(where)
    elif isinstance(v, dict):
        for k, vv in v.items():
            collect(k, where)
            collect(vv, where)
    elif isinstance(v, list):
        for vv in v:
            collect(vv, where)

# region + entities + poi of overworld
for sub in ("region", "entities", "poi"):
    d = os.path.join(DIM, sub)
    if not os.path.isdir(d):
        continue
    for fn in sorted(os.listdir(d)):
        if not fn.endswith(".mca"):
            continue
        for cx, cz, raw in scan_region.chunks(os.path.join(d, fn)):
            if raw is None:
                continue
            try:
                root = scan_region.nbt_reader_from_raw(raw)
            except Exception as e:
                continue
            collect(root, "%s/%s[%d,%d]" % (sub, fn, cx, cz))

# all .dat / player dat
for root2, dirs, fs in os.walk(SAVE):
    for f in fs:
        if not (f.endswith(".dat")):
            continue
        p = os.path.join(root2, f)
        try:
            collect(nbt.load(p), os.path.relpath(p, SAVE))
        except Exception:
            pass

def suspicious(s):
    if s.startswith("minecraft:") or s.startswith("minecraft."):
        return False
    if s in ("", " "):
        return False
    if re.fullmatch(r"[a-z0-9_.\-/]+", s) and ":" not in s:
        # plain lowercase identifier-ish -> likely vanilla key/name
        return False
    return True

hits = [(s, w) for s, w in strings.items() if suspicious(s)]
hits.sort(key=lambda x: (-len(x[0]), x[0]))
P("distinct strings total: %d" % len(strings))
P("suspicious: %d" % len(hits))
for s, w in hits:
    P("  %-60r  x%d  e.g. %s" % (s, len(w), sorted(w)[0]))

OUT.close()
