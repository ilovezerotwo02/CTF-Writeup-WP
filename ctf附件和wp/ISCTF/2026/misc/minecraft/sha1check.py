import sys, os, hashlib, zipfile, json, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\sha1check.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

ZIP = r"E:\BaiduNetdiskDownload\ISCTF.zip"
z = zipfile.ZipFile(ZIP)

# ---- 1. 读 index 34.json ----
idx_names = [n for n in z.namelist() if "/assets/indexes/" in n or n.startswith("assets/indexes/")]
P("index files: %r" % idx_names)
idx_path = [n for n in idx_names if n.endswith(".json")][0]
idx = json.loads(z.read(idx_path).decode("utf-8"))
objs = idx["objects"]
P("index objects: %d" % len(objs))

# ---- 2. 遍历 zip 内 assets/objects，算 sha1 与 size ----
entries = [n for n in z.namelist() if "/assets/objects/" in n and not n.endswith("/")]
P("zip object entries: %d" % len(entries))

mismatch_hash = []
mismatch_size = []
ok = 0
for n in entries:
    base = n.split("/assets/objects/", 1)[1]
    if "/" not in base: continue
    h_dir, h_file = base.split("/", 1)
    data = z.read(n)
    real = hashlib.sha1(data).hexdigest()
    if real != h_file:
        mismatch_hash.append((n, h_file, real, len(data)))
    # size 校验
    found = None
    for k, v in objs.items():
        if v["hash"] == h_file:
            found = v; break
    if found is None:
        pass
    elif found["size"] != len(data):
        mismatch_size.append((n, h_file, found["size"], len(data)))
    else:
        ok += 1

P("hash-verified OK: %d" % ok)
P("MISMATCH hash (%d):" % len(mismatch_hash))
for n, want, real, sz in mismatch_hash[:40]:
    P("   %s  name=%s real=%s size=%d" % (n, want[:40], real, sz))
P("MISMATCH size (%d):" % len(mismatch_size))
for n, h, want, real in mismatch_size[:40]:
    P("   %s  hash=%s index_size=%d file_size=%d" % (n, h[:40], want, real))

# ---- 3. index 里有、zip 里没有 ----
zip_hashes = set()
for n in entries:
    base = n.split("/assets/objects/", 1)[1]
    if "/" in base:
        zip_hashes.add(base.split("/", 1)[1])
missing = [(k, v) for k, v in objs.items() if v["hash"] not in zip_hashes]
P("index objects missing from zip: %d" % len(missing))
for k, v in missing[:20]:
    P("   %s size=%d hash=%s" % (k, v["size"], v["hash"][:40]))

OUT.close()
