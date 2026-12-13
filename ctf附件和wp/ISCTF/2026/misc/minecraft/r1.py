import sys, os, json, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
B = r"D:\桌面\笔记\src\isctf\misc\minecraft"
cmds = json.load(open(B + r"\commands.json", encoding="utf-8"))
print("total cmds:", len(cmds))
# 打印所有含 text 组件的命令中的文本
pat = re.compile(r'text:"([^"]*)"')
seen = []
for c in cmds:
    for t in pat.findall(c["cmd"]):
        if t not in seen:
            seen.append(t)
print("\n=== ALL text components (unique, in order) ===")
for i, t in enumerate(seen):
    print(f"[{i:2d}] {t!r}")
