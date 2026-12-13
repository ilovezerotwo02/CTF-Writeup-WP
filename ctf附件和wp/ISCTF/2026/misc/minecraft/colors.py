import sys, json, re, collections
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
P = r"D:\桌面\笔记\src\isctf\misc\minecraft\commands.json"
d = json.load(open(P, encoding="utf-8"))
print("type:", type(d), "len:", len(d))

# 统一成 [(file, chunk, cmd)]
items = []
if isinstance(d, list):
    for e in d:
        if isinstance(e, dict):
            items.append((e.get("file"), e.get("chunk"), e.get("cmd") or e.get("Command") or ""))
        elif isinstance(e, str):
            items.append((None, None, e))
print("items:", len(items))

ORDER = ["black", "dark_blue", "dark_green", "dark_aqua", "dark_red", "dark_purple",
         "gold", "gray", "dark_gray", "blue", "green", "aqua", "red", "light_purple",
         "yellow", "white"]
HEX = {c: "%x" % i for i, c in enumerate(ORDER)}

allc = []
per_cmd = []
for f, c, cmd in items:
    cs = re.findall(r'color:\s*"([a-z_]+)"', cmd)
    if cs:
        per_cmd.append((f, c, cs, cmd[:120]))
        allc.extend(cs)

print("\n== color occurrences in command order ==")
print("total colors:", len(allc))
print("sequence:", " ".join(allc))
print("as hex  :", "".join(HEX.get(x, "?") for x in allc))
h = "".join(HEX.get(x, "?") for x in allc)
print("len(hex):", len(h))
for k in range(0, len(h) - 1, 2):
    try:
        b = int(h[k:k+2], 16)
        print("   %02x %r" % (b, chr(b)))
    except Exception:
        break

print("\n== counter ==")
print(collections.Counter(allc))

print("\n== per command ==")
for f, c, cs, cmd in per_cmd:
    print("  %-14s %-10s %-22s %s" % (f, c, ",".join(cs), cmd))
