import zipfile, sys, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

Z = r"E:\BaiduNetdiskDownload\ISCTF.zip"
KEYS = [b"ISCTF", b"flag", b"Part 2", b"Part 3", b"ConGratu", b"Your_Own", b"C0mplet", b"on5_On", b"ISCTF{"]

z = zipfile.ZipFile(Z)
names = z.namelist()
# 只扫 libraries / natives / hmcl / exe
targets = [n for n in names if ("/libraries/" in n or "natives" in n or ".hmcl/" in n
                                or n.lower().endswith(".exe") or n.lower().endswith(".dll"))]
print("targets:", len(targets))

hits = []
for n in targets:
    info = z.getinfo(n)
    if info.file_size == 0:
        continue
    try:
        data = z.read(n)
    except Exception as e:
        print("ERR", n, e)
        continue
    # jar/zip 内是压缩的，先按原始字节扫（class 名字是明文存 strings，但 jar 内条目也压缩）
    for k in KEYS:
        if k in data:
            hits.append((n, k.decode(), info.file_size))
    # 若是 jar/zip，再进入内部扫一遍
    if n.endswith(".jar") or n.endswith(".zip"):
        import io
        try:
            inner = zipfile.ZipFile(io.BytesIO(data))
        except Exception:
            continue
        for inm in inner.namelist():
            try:
                d2 = inner.read(inm)
            except Exception:
                continue
            for k in KEYS:
                if k in d2:
                    hits.append((n + " :: " + inm, k.decode(), len(d2)))

print("hits:", len(hits))
for h in hits[:60]:
    print("  ", h)
