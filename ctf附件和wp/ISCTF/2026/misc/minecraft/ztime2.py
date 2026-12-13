import sys, os, zipfile
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUTER = r"E:\BaiduNetdiskDownload\ISCTF.zip"
z = zipfile.ZipFile(OUTER)
infos = z.infolist()

# 只看 2026 年 10 月以后的条目 —— 出题人编辑期
recent = [i for i in infos if i.date_time >= (2026, 10, 1, 0, 0, 0)]
recent.sort(key=lambda i: i.date_time)
print("entries modified >= 2026-10-01 :", len(recent))
print()
for i in recent:
    print("%s  %10d  %s" % (str(i.date_time), i.file_size, i.filename))

print("\n---- 2026-11-01 .. now, only non-asset-objects ----")
for i in recent:
    if "/assets/objects/" in i.filename:
        continue
    print("%s  %10d  %s" % (str(i.date_time), i.file_size, i.filename))
