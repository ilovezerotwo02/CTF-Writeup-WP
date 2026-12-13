import sys, zipfile, collections, datetime
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OUTER = r"E:\BaiduNetdiskDownload\ISCTF.zip"
z = zipfile.ZipFile(OUTER)

lines = []

# ---------- A. 非 assets/objects 条目，按时间排序 ----------
others = [i for i in z.infolist() if "/assets/objects/" not in i.filename]
others.sort(key=lambda i: i.date_time)
lines.append("=== A. non-object entries: %d ===" % len(others))
for i in others:
    lines.append("%s  %10d  %s" % (str(i.date_time), i.file_size, i.filename))

# ---------- B. assets/objects 按时间桶统计 ----------
objs = [i for i in z.infolist() if "/assets/objects/" in i.filename]
lines.append("")
lines.append("=== B. objects: %d ===" % len(objs))
bucket = collections.Counter(i.date_time[:3] for i in objs)
for k in sorted(bucket):
    lines.append("%s  %d" % (str(k), bucket[k]))

# ---------- C. objects 里所有 OggS / RIFF / fLaC 音频 ----------
lines.append("")
lines.append("=== C. audio-magic objects ===")
audio = []
for i in objs:
    d = z.read(i)
    magic = d[:4]
    if magic == b"OggS" or magic == b"RIFF" or magic == b"fLaC" or d[:2] == b"\xff\xfb":
        audio.append((i.date_time, i.filename, i.file_size, magic))
for t, n, s, m in sorted(audio):
    lines.append("%s  %10d  %s  %s" % (str(t), s, m, n))
lines.append("total audio objects: %d" % len(audio))

# ---------- D. 2026-11 之后改动的 objects（出题人编辑窗口） ----------
lines.append("")
lines.append("=== D. objects modified in 2026-11 ===")
nov = [i for i in objs if i.date_time >= (2026, 11, 1, 0, 0, 0)]
for i in sorted(nov, key=lambda x: x.date_time):
    d = z.read(i)[:8]
    lines.append("%s  %10d  %-22s  %s" % (str(i.date_time), i.file_size, repr(d), i.filename))

open(r"D:\桌面\笔记\src\isctf\misc\minecraft\zscan.txt", "w", encoding="utf-8").write("\n".join(lines))
print("written", len(lines), "lines")
