import sys, zipfile, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\sounds.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n")

JAR = r"D:\桌面\笔记\src\isctf\misc\minecraft\versions\ISCTF\ISCTF.jar"
z = zipfile.ZipFile(JAR)

# 1. 找所有 sounds.json
cands = [n for n in z.namelist() if n.endswith("sounds.json")]
P("sounds.json candidates:", cands)
for n in cands:
    i = z.getinfo(n)
    P("\n=== %s  size=%d  time=%s ===" % (n, i.file_size, i.date_time))
    raw = z.read(n).decode("utf-8")
    d = json.loads(raw)
    P("total keys:", len(d))
    hits = [k for k in d if "ham" in k.lower() or "dystopia" in k.lower() or "music_disc" in k.lower()]
    P("keys matching ham/dystopia/music_disc:", hits)
    for k in hits:
        P("  %-40s = %s" % (k, json.dumps(d[k], ensure_ascii=False)))

# 2. 找所有含 ham / dystopia 的 jar 条目内容（文本类）
P("\n\n=== scan ALL jar entries for 'ham'/'dystopia' byte patterns (text-ish only) ===")
cnt = 0
for n in z.namelist():
    if n.endswith("/"): continue
    low = n.lower()
    if not (low.endswith(".json") or low.endswith(".txt") or low.endswith(".mcfunction") or low.endswith(".snbt") or low.endswith(".nbt") or low.endswith(".properties") or low.endswith(".xml")):
        continue
    try:
        b = z.read(n)
    except Exception:
        continue
    if b"dystopia" in b or b"music_disc.ham" in b or b"jukebox_song.minecraft.ham" in b:
        cnt += 1
        i = z.getinfo(n)
        P("HIT %-70s size=%-10d time=%s" % (n, i.file_size, i.date_time))
P("hits:", cnt)
OUT.close()
print("done")
