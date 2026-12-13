import sys, os, glob, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import scan_region as S

ROOT = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF\dimensions\minecraft\overworld\region"
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\p1hex.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n")

def find_nodes(node, pred, acc=None):
    if acc is None: acc = []
    if isinstance(node, dict):
        if pred(node): acc.append(node)
        for v in node.values(): find_nodes(v, pred, acc)
    elif isinstance(node, list):
        for v in node: find_nodes(v, pred, acc)
    return acc

for fp in sorted(glob.glob(os.path.join(ROOT, "*.mca"))):
    fn = os.path.basename(fp)
    for cx, cz, raw in S.chunks(fp):
        try:
            root = S.nbt_reader_from_raw(raw)
        except Exception:
            continue
        if not isinstance(root, dict): continue
        for b in find_nodes(root, lambda d: isinstance(d.get("Command"), str) and "ISCTF" in d["Command"]):
            cmd = b["Command"]
            P("=== %s chunk[%d,%d] pos=(%s,%s,%s)" % (fn, cx, cz, b.get("x"), b.get("y"), b.get("z")))
            P("LEN", len(cmd))
            P("REPR", repr(cmd))
            P("--- hexdump of whole command ---")
            bb = cmd.encode("utf-8")
            for i in range(0, len(bb), 32):
                seg = bb[i:i+32]
                P("%04x  %-96s  %s" % (i, " ".join("%02x" % c for c in seg),
                                        "".join(chr(c) if 32 <= c < 127 else "." for c in seg)))
            P("--- the flag part chars ---")
            m = re.search(r'ISCTF\{[^"]*', cmd)
            if m:
                f = m.group(0)
                P("flagpart:", repr(f), "len", len(f))
                for ch in f:
                    P("   %r U+%04X" % (ch, ord(ch)))
OUT.close()
print("done")
