import sys, json, re, collections
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
d = json.load(open(r"D:\桌面\笔记\src\isctf\misc\minecraft\commands.json", encoding="utf-8"))
cmds = [e["cmd"] for e in d if isinstance(e, dict) and e.get("cmd")]

flags = ["bold", "italic", "underlined", "strikethrough", "obfuscated"]
print("== style flags across 183 commands ==")
for f in flags:
    hits = [c for c in cmds if re.search(f + r"\s*:\s*1b", c)]
    print("  %-14s %d" % (f, len(hits)))
    for h in hits[:10]:
        m = re.findall(r'\{[^{}]*' + f + r'[^{}]*\}', h)
        print("      ", m[:3])

print("\n== all text components with any style ==")
allcomp = []
for c in cmds:
    for m in re.finditer(r'\{text:"([^"]*)"([^{}]*)\}', c):
        allcomp.append((m.group(1), m.group(2).strip()))
cnt = collections.Counter(allcomp)
for (t, s), n in cnt.items():
    print("  %-40r style=%-40s x%d" % (t[:40], s[:40], n))

print("\n== numeric values in attribute commands ==")
vals = collections.Counter()
for c in cmds:
    for m in re.finditer(r'attribute\s+@s\s+(\S+)\s+(\S+)\s+(\S+)', c):
        vals[(m.group(1), m.group(2))] += 1
for k, n in sorted(vals.items())[:40]:
    print("  ", k, n)
