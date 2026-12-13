import sys, json, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\allquoted.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n")

cmds = json.load(open(r"D:\桌面\笔记\src\isctf\misc\minecraft\commands.json", encoding="utf-8"))
P("total commands:", len(cmds))
seen = {}
for e in cmds:
    c = e["cmd"]
    # 抓所有双引号字符串（含转义）
    for m in re.finditer(r'"((?:[^"\\]|\\.)*)"', c):
        s = m.group(1)
        if s not in seen:
            seen[s] = []
        seen[s].append((e["file"], e["chunk"]))
P("\n=== all quoted strings (%d unique) ===" % len(seen))
for s, locs in seen.items():
    P("  %-60r  x%d  first=%s" % (s, len(locs), locs[0]))

P("\n=== data / item / components commands (full) ===")
for e in cmds:
    c = e["cmd"]
    if re.search(r'\bdata\b|\bitem\b|components|written_book|book', c):
        P("\n[%s %s] %s" % (e["file"], e["chunk"], c))
OUT.close()
print("done")
