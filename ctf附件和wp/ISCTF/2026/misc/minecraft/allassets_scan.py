import sys, os, zipfile
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\allassets_scan.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

ZIP = r"E:\BaiduNetdiskDownload\ISCTF.zip"
z = zipfile.ZipFile(ZIP)
KEYS = [b"ISCTF", b"Part 2", b"Part 3", b"ConGratu", b"Your_Own", b"C0mplet", b"on5_On", b"f00001111"]
hits = 0
n = 0
for info in z.infolist():
    n += 1
    name = info.filename
    if name.endswith("/"): continue
    if "/assets/objects/" not in name and "/saves/" not in name and "/versions/" not in name:
        continue
    try:
        data = z.read(name)
    except Exception:
        continue
    for k in KEYS:
        c = data.count(k)
        if c:
            P("HIT %-12s x%d  %s  (%d bytes)" % (k.decode(), c, name, len(data)))
            hits += 1
P("\nscanned entries:", n, " hits:", hits)
OUT.close()
