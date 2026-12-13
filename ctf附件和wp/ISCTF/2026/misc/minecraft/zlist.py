import sys, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
R = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF"
for root, dirs, files in os.walk(R):
    rel = os.path.relpath(root, R)
    for f in sorted(files):
        p = os.path.join(root, f)
        print(f"{os.path.getsize(p):>12,}  {os.path.join(rel,f) if rel!='.' else f}")
