import sys, zipfile, json, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\assetlate.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n")

ZIP = r"E:\BaiduNetdiskDownload\ISCTF.zip"
z = zipfile.ZipFile(ZIP)

P("=== assets/objects entries with time >= 2026-11-01 21:00:00 (i.e. after bulk extraction) ===")
for i in z.infolist():
    n = i.filename
    if not n.startswith(".minecraft/assets/objects/"): continue
    if n.endswith("/"): continue
    if i.date_time >= (2026, 11, 1, 21, 0, 0):
        P("  %-70s %10d  %s" % (n, i.file_size, i.date_time))

P("\n=== assets/indexes entries ===")
for i in z.infolist():
    if i.filename.startswith(".minecraft/assets/indexes/") and not i.filename.endswith("/"):
        P("  %-70s %10d  %s" % (i.filename, i.file_size, i.date_time))

P("\n=== other .minecraft non-libraries entries with time >= 2026-11-01 21:00 ===")
for i in z.infolist():
    n = i.filename
    if n.endswith("/"): continue
    if "/libraries/" in n: continue
    if n.startswith(".minecraft/assets/"): continue
    if i.date_time >= (2026, 11, 1, 21, 0, 0):
        P("  %-85s %10d  %s" % (n, i.file_size, i.date_time))

# ISCTF.json 扫
P("\n=== ISCTF.json scan ===")
raw = z.read(".minecraft/versions/ISCTF/ISCTF.json")
P("size:", len(raw), "time:", z.getinfo(".minecraft/versions/ISCTF/ISCTF.json").date_time)
d = json.loads(raw.decode("utf-8"))
P("top keys:", list(d.keys()))
P("id:", d.get("id"), "| type:", d.get("type"), "| mainClass:", d.get("mainClass"))
P("assetIndex:", d.get("assetIndex"))
P("inheritsFrom:", d.get("inheritsFrom"))
P("arguments present:", "arguments" in d)
# 找非原版可疑串
s = raw.decode("utf-8", "replace")
for kw in ("ISCTF{", "flag", "ham", "dystopia", "ConGratu1ati", "on5_On", "Your_Own"):
    P("  keyword %-14s count=%d" % (kw, s.count(kw)))
# 列出所有 libraries 里非 mojang 的 groupId
libs = d.get("libraries", [])
P("libraries:", len(libs))
groups = {}
for L in libs:
    nm = L.get("name", "")
    g = nm.split(":")[0]
    groups[g] = groups.get(g, 0) + 1
P("groups:", json.dumps(groups, ensure_ascii=False))
OUT.close()
print("done")
