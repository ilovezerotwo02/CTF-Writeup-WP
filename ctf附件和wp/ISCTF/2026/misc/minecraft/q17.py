import sys, os, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
B = r"D:\桌面\笔记\src\isctf\misc\minecraft"
cmds = json.load(open(B + r"\commands.json", encoding="utf-8"))
lines = []
for i, c in enumerate(cmds):
    lines.append(f"[{i:3d}] {c.get('file','?')} {c.get('chunk','?')} :: {c['cmd']}")
open(B + r"\allcmds.txt", "w", encoding="utf-8").write("\n".join(lines))
print("written", len(lines))
# 统计命令类型
import re
kinds = {}
for c in cmds:
    k = c["cmd"].split()[0] if c["cmd"].split() else "?"
    if k == "execute":
        m = re.search(r"\brun (\w+)", c["cmd"])
        k = "execute->" + (m.group(1) if m else "?")
    kinds[k] = kinds.get(k, 0) + 1
for k, v in sorted(kinds.items(), key=lambda x: -x[1]):
    print(f"{v:4d}  {k}")
