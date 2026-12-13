import sys, os, zipfile, json, glob
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, r"D:\桌面\笔记\src\isctf\misc\minecraft")
import nbt

BASE = r"D:\桌面\笔记\src\isctf\misc\minecraft"
SAVE = os.path.join(BASE, "saves", "ISCTF")
z = zipfile.ZipFile(os.path.join(BASE, "versions", "ISCTF", "ISCTF.jar"))

# ---------- 1) players/data/*.dat_old ----------
print("=" * 78)
print("[1] player .dat_old vs .dat")
for p in sorted(glob.glob(os.path.join(SAVE, "players", "data", "*.dat*"))):
    print("\n--", os.path.basename(p), os.path.getsize(p))
    d = nbt.load(p)
    inv = d.get("Inventory") or []
    print("   Inventory:", len(inv))
    for it in inv:
        comp = it.get("components") or {}
        bk = comp.get("minecraft:written_book_content")
        if bk:
            print("   BOOK title=%r author=%r" % (bk.get("title"), bk.get("author")))
            for i, pg in enumerate(bk.get("pages", [])):
                print("      PAGE %d: %r" % (i, pg))
        else:
            print("   item:", it.get("id"), it.get("count"), "keys", list(it.keys()))

# ---------- 2) jukebox_song json 原文 ----------
print("\n" + "=" * 78)
print("[2] data/minecraft/jukebox_song/*.json raw")
for n in z.namelist():
    if "jukebox_song" in n:
        print("\n--", n)
        print(z.read(n).decode("utf-8", "replace"))

# ---------- 3) postcredits.txt 原文 ----------
print("\n" + "=" * 78)
print("[3] postcredits.txt raw")
print(repr(z.read("assets/minecraft/texts/postcredits.txt").decode("utf-8", "replace")))

# ---------- 4) credits.json 名单里找中文/异常 ----------
print("\n" + "=" * 78)
print("[4] credits.json entries")
cj = json.loads(z.read("assets/minecraft/texts/credits.json").decode("utf-8", "replace"))
print("top-level list:", len(cj))
for sec in cj:
    t = sec.get("section") or sec.get("title") or ""
    print("\n== section:", t)
    for d in sec.get("disciplines", []):
        print("   -", d.get("discipline"), "|", [x.get("name") for x in d.get("titles", [])][:6])
    for x in sec.get("titles", []):
        print("   title:", x)
