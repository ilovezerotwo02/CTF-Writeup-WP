import sys, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
B = r"D:\桌面\笔记\src\isctf\misc\minecraft"
s = open(B + r"\end_poem.txt", encoding="utf-8", errors="replace").read()
lines = s.split("\n")
print("total lines:", len(lines), "total chars:", len(s))
print("count of \\u00a7 :", s.count("\u00a7"))
print()
for i, ln in enumerate(lines, 1):
    if "\u00a7" in ln:
        codes = re.findall("\u00a7(.)", ln)
        print(f"{i:4d} [{len(codes)}] {codes}  | {ln!r}")
