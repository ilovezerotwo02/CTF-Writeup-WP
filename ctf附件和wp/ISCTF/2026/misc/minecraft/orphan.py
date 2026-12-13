import sys, os, zipfile, json, hashlib
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\orphan.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

ZIP = r"E:\BaiduNetdiskDownload\ISCTF.zip"
z = zipfile.ZipFile(ZIP)
names = z.namelist()

# 1) 所有 indexes 文件
idx = [n for n in names if "/assets/indexes/" in n]
P("=== indexes ===")
for n in idx:
    P("  ", n, z.getinfo(n).file_size, z.getinfo(n).date_time)

# 2) 合并所有 index 里的 hash 集合
have = set()
for n in idx:
    if not n.endswith(".json"): continue
    try:
        j = json.loads(z.read(n))
    except Exception as e:
        P("  json fail", n, e); continue
    objs = j.get("objects", {})
    for k, v in objs.items():
        have.add(v["hash"])
    P("  %s -> %d objects" % (n, len(objs)))

# 3) objects 目录里的全部文件
pref = {}
for n in names:
    if "/assets/objects/" not in n: continue
    rel = n.split("/assets/objects/", 1)[1]
    if rel.endswith("/"): continue
    pref[rel] = n
P("\n=== objects files on disk:", len(pref))
P("=== hashes in index:", len(have))

# 4) 找孤儿（磁盘有、index 无）
orphans = []
for rel, full in pref.items():
    h = rel.split("/")[-1]
    if h not in have:
        orphans.append((rel, full, z.getinfo(full).file_size, z.getinfo(full).date_time))
P("\n=== ORPHAN objects (on disk, not in any index):", len(orphans))
for rel, full, sz, dt in sorted(orphans, key=lambda x: -x[2])[:80]:
    P("  %-45s %10d  %s" % (rel, sz, dt))

# 5) index 里有、磁盘无（缺失）
missing = [h for h in have if h not in {r.split("/")[-1] for r in pref}]
P("\n=== hashes in index but missing on disk:", len(missing))
for h in missing[:20]: P("   ", h)

# 6) objects 里非标准扩展/异常大小
P("\n=== objects by size desc (top 30) ===")
for rel, full, sz, dt in sorted([(r, f, z.getinfo(f).file_size, z.getinfo(f).date_time) for r, f in pref.items()], key=lambda x: -x[2])[:30]:
    P("  %-45s %10d  %s" % (rel, sz, dt))
OUT.close()
