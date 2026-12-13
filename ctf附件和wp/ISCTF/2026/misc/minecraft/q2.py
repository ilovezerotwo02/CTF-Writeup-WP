import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
B = r"D:\桌面\笔记\src\isctf\misc\minecraft"
for root, dirs, files in os.walk(B):
    if "assets" in root and os.sep + "objects" in root: continue
    depth = root[len(B):].count(os.sep)
    if depth > 7: continue
    print("  " * depth + "[" + os.path.basename(root) + "]/")
    for f in files:
        p = os.path.join(root, f)
        print("  " * (depth + 1) + f"{f}  ({os.path.getsize(p)})")
