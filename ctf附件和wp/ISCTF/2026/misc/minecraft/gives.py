import sys, json, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
d = json.load(open(r"D:\桌面\笔记\src\isctf\misc\minecraft\commands.json", encoding="utf-8"))
cmds = [(e.get("file"), e.get("chunk"), e.get("cmd", "")) for e in d if isinstance(e, dict)]

print("=== all commands containing 'give' ===")
n = 0
for f, c, cmd in cmds:
    if re.search(r'\bgive\b', cmd):
        n += 1
        print("\n[%d] %s %s" % (n, f, c))
        print("   ", cmd)
print("\ntotal give:", n)

print("\n=== any command with brackets/components ===")
for f, c, cmd in cmds:
    if "[" in cmd and "give" in cmd:
        pass

print("\n=== all commands containing 'item ' or 'custom_name' or 'item_name' ===")
for f, c, cmd in cmds:
    if re.search(r'custom_name|item_name|\bitem\s+replace|\bitem\s+modify', cmd):
        print("  ", cmd[:300])

print("\n=== distinct item ids given ===")
ids = {}
for f, c, cmd in cmds:
    for m in re.finditer(r'give\s+@s\s+(minecraft:[a-z_0-9]+)', cmd):
        ids[m.group(1)] = ids.get(m.group(1), 0) + 1
for k, v in sorted(ids.items(), key=lambda x: -x[1]):
    print("  %-45s %d" % (k, v))
