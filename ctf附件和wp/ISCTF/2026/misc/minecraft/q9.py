import sys, os, json, zipfile
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
B = r"D:\桌面\笔记\src\isctf\misc\minecraft"
J = os.path.join(B, "versions", "ISCTF", "ISCTF.jar")
z = zipfile.ZipFile(J)
names = [n for n in z.namelist() if n.startswith("assets/minecraft/texts/")]
print("texts entries:", names)
for n in names:
    b = z.read(n)
    print("="*70); print(n, len(b))
    try:
        s = b.decode("utf-8")
    except:
        s = b.decode("gbk", "replace")
    print(repr(s[:400]))
# 也找所有含 § 的资源
print("\n\n=== files containing U+00A7 ===")
cnt = 0
for n in z.namelist():
    if n.endswith("/"): continue
    try:
        b = z.read(n)
    except Exception:
        continue
    if b"\xc2\xa7" in b:
        print("  ", n, len(b))
        cnt += 1
print("total:", cnt)
