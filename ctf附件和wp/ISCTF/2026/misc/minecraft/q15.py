import sys, zipfile, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
Z = r"E:\BaiduNetdiskDownload\ISCTF.zip"
z = zipfile.ZipFile(Z)
pats = [b"ISCTF{", b"ISCTF", b"Part 2", b"Part 3", b"flag{", b"ConGratu", b"C0mpleting", b"Your_Own", b"on5_On"]
hits = {}
for i in z.infolist():
    if i.is_dir() or i.file_size == 0: continue
    n = i.filename
    if "/libraries/" in n or n.endswith((".dll", ".exe")): continue
    try:
        b = z.read(n)
    except Exception:
        continue
    for p in pats:
        if p in b:
            hits.setdefault(p.decode(), []).append(n)
for k, v in hits.items():
    print("="*70); print(k, len(v))
    for n in v[:40]: print("   ", n)
