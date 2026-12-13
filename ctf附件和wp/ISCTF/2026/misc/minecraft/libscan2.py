import zipfile, sys, io, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

Z = r"E:\BaiduNetdiskDownload\ISCTF.zip"
# 只保留高特异度关键词，去掉 flag / ISCTF（在第三方库里命中太多噪音）
KEYS = [b"ISCTF{", b"ConGratu", b"Your_Own", b"C0mplet", b"on5_On", b"Part 2:", b"Part 3:", b"ctf{"]

z = zipfile.ZipFile(Z)
names = z.namelist()
targets = [n for n in names if ("/libraries/" in n or "natives" in n or ".hmcl/" in n
                                or n.lower().endswith(".exe") or n.lower().endswith(".dll"))]
print("targets:", len(targets))

hits = []
scanned_inner = 0
for n in targets:
    info = z.getinfo(n)
    if info.file_size == 0:
        continue
    try:
        data = z.read(n)
    except Exception as e:
        print("ERR", n, e)
        continue
    for k in KEYS:
        if k in data:
            hits.append((n, k.decode(), info.file_size))
    if n.endswith(".jar") or n.endswith(".zip"):
        try:
            inner = zipfile.ZipFile(io.BytesIO(data))
        except Exception:
            continue
        for inm in inner.namelist():
            scanned_inner += 1
            try:
                d2 = inner.read(inm)
            except Exception:
                continue
            for k in KEYS:
                if k in d2:
                    hits.append((n + " :: " + inm, k.decode(), len(d2)))

print("inner entries scanned:", scanned_inner)
print("hits:", len(hits))
for h in hits:
    print("  ", h)
