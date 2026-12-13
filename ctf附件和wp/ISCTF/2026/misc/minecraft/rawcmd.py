import json, sys, io, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

P = r"D:\桌面\笔记\src\isctf\misc\minecraft\commands.json"
cmds = json.load(open(P, encoding="utf-8"))
print("total commands:", len(cmds))

# 1) 精确打印所有含 tellraw 的命令原文
for i, c in enumerate(cmds):
    s = c["cmd"] if isinstance(c, dict) else c
    if "tellraw" in s:
        print("\n=== tellraw #%d  file=%s chunk=%s" % (i, c.get("file"), c.get("chunk")))
        print(s)
        # 找 JSON 数组部分
        j = s.find("[")
        if j >= 0:
            raw = s[j:]
            try:
                obj = json.loads(raw)
                print("--- parsed components:", len(obj))
                for k, comp in enumerate(obj):
                    print("   [%d] %r" % (k, comp))
            except Exception as e:
                print("json parse fail:", e)

# 2) 所有命令里出现 '}' 或 'ISCTF' 的
print("\n=== commands containing ISCTF ===")
for i, c in enumerate(cmds):
    s = c["cmd"] if isinstance(c, dict) else c
    if "ISCTF" in s:
        print(i, c.get("file"), c.get("chunk"))
        print("   ", s)

# 3) 所有 title/subtitle 组件原文（可能有隐藏组件）
print("\n=== title components ===")
seen = set()
for i, c in enumerate(cmds):
    s = c["cmd"] if isinstance(c, dict) else c
    if " title " in s and s not in seen:
        seen.add(s)
print("unique title cmds:", len(seen))
for s in sorted(seen)[:40]:
    print("  ", s)
