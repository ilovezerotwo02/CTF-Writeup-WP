import sys, os, json, zipfile, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = r"D:\桌面\笔记\src\isctf\misc\minecraft"
JAR = os.path.join(BASE, "versions", "ISCTF", "ISCTF.jar")
if not os.path.exists(JAR):
    JAR = os.path.join(BASE, ".minecraft", "versions", "ISCTF", "ISCTF.jar")
print("jar:", JAR, os.path.exists(JAR))

z = zipfile.ZipFile(JAR)

# ---------- splashes.txt ----------
print("\n" + "=" * 78)
print("[splashes.txt]")
sp = z.read("assets/minecraft/texts/splashes.txt").decode("utf-8", "replace")
lines = sp.splitlines()
print("lines:", len(lines))
for i, l in enumerate(lines):
    print("  %3d | %s" % (i, l))

# ---------- end.txt 结构 ----------
print("\n" + "=" * 78)
print("[end.txt structure]")
en = z.read("assets/minecraft/texts/end.txt").decode("utf-8", "replace")
el = en.split("\n")
print("lines:", len(el))
print("\n--- line: len | first char | repr(short) ---")
for i, l in enumerate(el):
    s = l.strip()
    print("  %3d | %4d | %-4s | %s" % (i, len(l), (s[:1] if s else ""), (l[:60] + ("..." if len(l) > 60 else ""))))
