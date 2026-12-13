import sys, os, zipfile, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = r"D:\桌面\笔记\src\isctf\misc\minecraft"
z = zipfile.ZipFile(os.path.join(BASE, "versions", "ISCTF", "ISCTF.jar"))

sp = z.read("assets/minecraft/texts/splashes.txt").decode("utf-8", "replace")
lines = sp.split("\n")
print("lines:", len(lines), "chars:", len(sp))
print("\n--- lines with CJK or unusual chars ---")
for i, l in enumerate(lines):
    cjk = [ch for ch in l if "\u4e00" <= ch <= "\u9fff" or "\u3000" <= ch <= "\u303f" or "\uff00" <= ch <= "\uffef"]
    if cjk:
        print("%4d | %r   CJK=%s" % (i, l, cjk))

print("\n--- tail 20 lines ---")
for i in range(max(0, len(lines) - 20), len(lines)):
    print("%4d | %r" % (i, lines[i]))

print("\n--- any line whose length differs from vanilla-ish? top 15 longest ---")
idx = sorted(range(len(lines)), key=lambda i: -len(lines[i]))[:15]
for i in sorted(idx):
    print("%4d len=%3d | %r" % (i, len(lines[i]), lines[i]))

print("\n--- first chars of every line (acrostic) ---")
acro = "".join(l[:1] for l in lines if l.strip())
print(repr(acro[:400]))

# 三个 lang 文件
print("\n--- lang files ---")
for n in z.namelist():
    if n.startswith("assets/minecraft/lang/"):
        print("  ", n, len(z.read(n)))
