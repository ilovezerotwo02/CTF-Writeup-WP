import sys, zipfile, hashlib, base64, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\sigaudit.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

jar = r"D:\桌面\笔记\src\isctf\misc\minecraft\versions\ISCTF\ISCTF.jar"
z = zipfile.ZipFile(jar)
names = z.namelist()

# --- 1. 正确展开 MANIFEST 的 72 字节续行 ---
mf = z.read("META-INF/MANIFEST.MF").decode("utf-8", "replace")
raw_lines = mf.split("\r\n") if "\r\n" in mf else mf.split("\n")
logical = []
for ln in raw_lines:
    if ln.startswith(" ") and logical:
        logical[-1] += ln[1:]
    else:
        logical.append(ln)
P("logical lines = %d" % len(logical))

digests = {}
cur = None
for ln in logical:
    if ln.startswith("Name: "):
        cur = ln[6:].strip()
    elif ln.startswith("SHA-384-Digest: ") and cur:
        digests[cur] = ln[16:].strip()
        cur = None
P("digest entries = %d" % len(digests))

# --- 2. 校验 ---
ok = 0; bad = []
missing_file = []
for n, dg in digests.items():
    if n not in names:
        missing_file.append(n); continue
    h = hashlib.sha384(z.read(n)).digest()
    if base64.b64encode(h).decode() == dg:
        ok += 1
    else:
        bad.append(n)
P("\n=== 摘要校验 ===")
P("  digest OK      : %d" % ok)
P("  digest MISMATCH: %d" % len(bad))
for n in bad:
    P("    MODIFIED %s" % n)
P("  listed but absent from jar: %d" % len(missing_file))
for n in missing_file[:20]:
    P("    ABSENT %s" % n)

# --- 3. jar 里有但 MANIFEST 没登记的文件（= 作者新增）---
dirs = {n for n in names if n.endswith("/")}
extra = [n for n in names if n not in digests and n not in dirs
         and not n.startswith("META-INF/")]
P("\n=== jar 内未在 MANIFEST 登记的文件（除目录/META-INF）: %d ===" % len(extra))
# 按扩展名/目录归类
from collections import Counter
c = Counter()
for n in extra:
    if n.endswith(".json"): c["json"] += 1
    elif n.endswith(".class"): c["class"] += 1
    elif n.endswith(".nbt"): c["nbt"] += 1
    elif n.endswith(".png"): c["png"] += 1
    else: c[n.rsplit(".", 1)[-1][:12]] += 1
P("  按类型: %r" % dict(c))
P("  全部列出（最多 300）:")
for n in extra[:300]:
    P("    NEW %s" % n)
z.close()
OUT.close()
