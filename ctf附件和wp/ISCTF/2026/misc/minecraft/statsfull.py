import sys, json, os
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
B = r"D:\桌面\笔记\src\isctf\misc\minecraft\saves\ISCTF"
p = os.path.join(B, "players", "stats", "a01e3843-e521-3998-958a-f459800e4d11.json")
d = json.load(open(p, encoding="utf-8"))
print("top keys:", list(d.keys()))
for cat, kv in d.items():
    print("==", cat, len(kv))
    for k, v in kv.items():
        print("   %-45s %s" % (k, v))
