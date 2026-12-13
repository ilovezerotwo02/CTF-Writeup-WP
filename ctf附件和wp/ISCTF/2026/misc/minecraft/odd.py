import sys, os, json, binascii
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import nbt

OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\odd.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

SAVE = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF"

# 1) session.lock
sl = os.path.join(SAVE, "session.lock")
raw = open(sl, "rb").read()
P("session.lock size=%d hex=%s" % (len(raw), raw.hex()))
P("  as int64 be =", int.from_bytes(raw, "big"), " ascii=", raw)

# 2) level.dat vs level.dat_old 全字段 diff
def flat(v, prefix=""):
    out = {}
    if isinstance(v, dict):
        for k, vv in v.items():
            out.update(flat(vv, prefix + "/" + str(k)))
    elif isinstance(v, list):
        out[prefix] = repr(v)
    else:
        out[prefix] = v
    return out

a = flat(nbt.load(os.path.join(SAVE, "level.dat")))
b = flat(nbt.load(os.path.join(SAVE, "level.dat_old")))
P("\nlevel.dat keys=%d  level.dat_old keys=%d" % (len(a), len(b)))
keys = sorted(set(a) | set(b))
diff = 0
for k in keys:
    va, vb = a.get(k, "<MISSING>"), b.get(k, "<MISSING>")
    if va != vb:
        diff += 1
        P("  DIFF %s : current=%r  old=%r" % (k, va, vb))
P("total diffs:", diff)

# 3) 所有存档文件按大小排序，标出可疑的小文件
P("\n--- all save files by size ---")
files = []
for root, dirs, fs in os.walk(SAVE):
    for f in fs:
        p = os.path.join(root, f)
        files.append((os.path.getsize(p), os.path.relpath(p, SAVE)))
files.sort()
for s, p in files:
    P("  %10d  %s" % (s, p))

OUT.close()
