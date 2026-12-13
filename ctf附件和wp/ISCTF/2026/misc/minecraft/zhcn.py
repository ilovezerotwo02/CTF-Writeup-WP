import sys, zipfile, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\zhcn.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

ZIP = r"E:\BaiduNetdiskDownload\ISCTF.zip"
z = zipfile.ZipFile(ZIP)
H = "89515fcba78ad7a7eb961fb7ad5142e1498a923f"
d = json.loads(z.read(".minecraft/assets/objects/%s/%s" % (H[:2], H)).decode("utf-8"))
P("zh_cn.json keys:", len(d))

TOKENS = ["ISCTF", "isctf", "flag", "Flag", "FLAG", "ConGratu", "C0mplet", "on5", "Your_Own",
          "Part 1", "Part 2", "Part 3", "morse", "Morse", "base32", "Base32",
          "f00001111", "ham", "dystopia", "宇宙", "唱片", "摩斯", "密码"]

P("\n=== token hits in KEYS ===")
for k in d:
    for t in TOKENS:
        if t in k:
            P("  KEY %-70s -> %r" % (k, d[k])); break

P("\n=== token hits in VALUES ===")
hit = 0
for k, v in d.items():
    if not isinstance(v, str): continue
    for t in TOKENS:
        if t in v:
            P("  %-60s = %r" % (k, v)); hit += 1; break
P("value hits:", hit)

P("\n=== jukebox / record related keys ===")
for k, v in d.items():
    if "jukebox" in k or "music_disc" in k or "record" in k:
        P("  %-60s = %r" % (k, v))

P("\n=== values with non-CJK non-standard chars ===")
odd = []
for k, v in d.items():
    if not isinstance(v, str): continue
    for ch in v:
        o = ord(ch)
        if o > 127 and not (0x4E00 <= o <= 0x9FFF) and not (0x3000 <= o <= 0x303F) and not (0xFF00 <= o <= 0xFFEF) and ch not in "，。！？、；：“”‘’（）《》—…·":
            odd.append((k, v)); break
P("odd count:", len(odd))
for k, v in odd[:80]:
    P("  %-60s = %r" % (k, v))

# 与 jar 内 en_us.json 键集比对
en = json.loads(z.read(".minecraft/versions/ISCTF/assets/minecraft/lang/en_us.json").decode("utf-8")) if ".minecraft/versions/ISCTF/assets/minecraft/lang/en_us.json" in z.namelist() else None
if en is None:
    P("\n(en_us.json not inside jar path; skipping keyset diff)")
else:
    only_zh = set(d) - set(en)
    only_en = set(en) - set(d)
    P("\nkeys only in zh_cn:", len(only_zh))
    for k in sorted(only_zh)[:50]: P("   +", k, "=", repr(d[k])[:120])
    P("keys only in en_us:", len(only_en))
    for k in sorted(only_en)[:50]: P("   -", k)
OUT.close()
print("done")
