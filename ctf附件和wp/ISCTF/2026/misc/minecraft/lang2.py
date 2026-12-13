import sys, zipfile, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\lang2.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s+"\n")

JAR = r"D:\桌面\笔记\src\isctf\misc\minecraft\versions\ISCTF\ISCTF.jar"
z = zipfile.ZipFile(JAR)
raw = z.read("assets/minecraft/lang/en_us.json").decode("utf-8")
d = json.loads(raw)
P("keys:", len(d))

P("\n=== every key containing 'jukebox' or 'music_disc' or 'ham' or 'dystopia' ===")
for k, v in d.items():
    kl = k.lower()
    if "jukebox" in kl or "music_disc" in kl or "ham" == kl.split(".")[-1] or "dystopia" in kl:
        P("  %-55s = %r" % (k, v))

P("\n=== keys whose VALUE mentions ham/dystopia/universal/utopia ===")
for k, v in d.items():
    if isinstance(v, str):
        vl = v.lower()
        for t in ("ham", "dystopia", "universal", "utopia", "乌托邦", "宇宙"):
            if t in vl:
                P("  %-55s = %r" % (k, v)); break

# 统计所有 CJK 值 + 所有非 ASCII 值
P("\n=== values with non-ASCII ===")
n = 0
for k, v in d.items():
    if not isinstance(v, str): continue
    if any(ord(c) > 127 for c in v):
        P("  %-55s = %r" % (k, v)); n += 1
P("count:", n)
OUT.close()
print("done")
