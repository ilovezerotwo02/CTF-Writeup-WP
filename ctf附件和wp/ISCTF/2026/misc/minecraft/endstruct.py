import sys, os, zipfile
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = r"D:\桌面\笔记\src\isctf\misc\minecraft"
JAR = os.path.join(BASE, "versions", "ISCTF", "ISCTF.jar")
z = zipfile.ZipFile(JAR)

out = open(os.path.join(BASE, "end_struct.txt"), "w", encoding="utf-8")
en = z.read("assets/minecraft/texts/end.txt").decode("utf-8", "replace")
el = en.split("\n")
print("end.txt lines:", len(el), "chars:", len(en))

for i, l in enumerate(el):
    s = l.strip()
    head = s[:1] if s else ""
    out.write("%3d | len=%4d | %s | %s\n" % (i, len(l), head, l))
out.close()

# 关键：只看含 § 的行，以及它们的行号/长度/首字
print("\n--- lines containing § ---")
for i, l in enumerate(el):
    if "\u00a7" in l:
        print("%3d | %s" % (i, l))

# 藏头检查：每行第一个字符
print("\n--- acrostic (first char of each non-empty line) ---")
acro = "".join(l.strip()[:1] for l in el if l.strip())
print(repr(acro))
print("len", len(acro))
