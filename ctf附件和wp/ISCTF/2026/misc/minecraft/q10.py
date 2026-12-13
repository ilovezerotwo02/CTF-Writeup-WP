import sys, os, zipfile, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
B = r"D:\桌面\笔记\src\isctf\misc\minecraft"
z = zipfile.ZipFile(os.path.join(B, "versions", "ISCTF", "ISCTF.jar"))
b = z.read("assets/minecraft/texts/end.txt")
print("len", len(b))
print("raw 0xA7 count:", b.count(b"\xa7"))
print("utf8 C2A7 count:", b.count(b"\xc2\xa7"))
# 尝试严格 utf-8 解码
try:
    s = b.decode("utf-8")
    print("strict utf-8 OK, chars", len(s))
except UnicodeDecodeError as e:
    print("strict utf-8 FAIL:", e)
    s = b.decode("utf-8", "replace")
# 逐行打印所有非中文/非ASCII 字符
print("\n--- 非 CJK 非 ASCII 字符出现位置 ---")
for i, ch in enumerate(s):
    o = ord(ch)
    if o < 128: continue
    if 0x4E00 <= o <= 0x9FFF: continue
    if 0x3000 <= o <= 0x303F: continue
    if 0xFF00 <= o <= 0xFFEF: continue
    print(f"  pos {i}: U+{o:04X} {ch!r}")
print("\n--- 全部行 ---")
for i, ln in enumerate(s.split("\n"), 1):
    print(f"{i:4d}| {ln}")
