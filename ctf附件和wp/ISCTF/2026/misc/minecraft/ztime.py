import sys, os, zipfile
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = r"D:\桌面\笔记\src\isctf\misc\minecraft"
JAR = os.path.join(BASE, "versions", "ISCTF", "ISCTF.jar")
OUTER = r"E:\BaiduNetdiskDownload\ISCTF.zip"

def scan(path, label, limit=400):
    print("=" * 78)
    print(label, path)
    z = zipfile.ZipFile(path)
    infos = z.infolist()
    print("entries:", len(infos))
    c = Counter(i.date_time for i in infos)
    print("\n-- date_time histogram (top 20) --")
    for dt, n in c.most_common(20):
        print("   %s : %6d" % (str(dt), n))
    print("\n-- entries NOT in the most common timestamp --")
    if not c:
        return
    common = c.most_common(1)[0][0]
    odd = [i for i in infos if i.date_time != common]
    print("odd count:", len(odd))
    odd.sort(key=lambda i: (i.date_time, i.filename))
    for i in odd[:limit]:
        print("   %s  %9d  %s" % (str(i.date_time), i.file_size, i.filename))
    if len(odd) > limit:
        print("   ... %d more" % (len(odd) - limit))

scan(JAR, "[JAR]")
scan(OUTER, "[OUTER ZIP]")
