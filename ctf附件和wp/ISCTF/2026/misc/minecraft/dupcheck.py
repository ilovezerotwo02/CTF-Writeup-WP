import sys, zipfile, collections, io
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# 1) duplicate names in outer zip
z = zipfile.ZipFile(r"E:\BaiduNetdiskDownload\ISCTF.zip")
names = z.namelist()
dup = [n for n, c in collections.Counter(names).items() if c > 1]
print("outer zip entries:", len(names), "duplicate names:", len(dup))
for d in dup[:20]:
    print("   DUP", d, collections.Counter(names)[d])

# 2) duplicate names inside ISCTF.jar
inner = z.read(".minecraft/versions/ISCTF/ISCTF.jar")
print("\njar size:", len(inner))
jz = zipfile.ZipFile(io.BytesIO(inner))
jnames = jz.namelist()
jdup = [n for n, c in collections.Counter(jnames).items() if c > 1]
print("jar entries:", len(jnames), "duplicate names:", len(jdup))
for d in jdup[:40]:
    print("   JDUP", d, collections.Counter(jnames)[d])

# 3) also check the two jukebox jsons' raw bytes fully
for n in ("data/minecraft/jukebox_song/ham.json", "data/minecraft/jukebox_song/dystopia.json"):
    if n in jnames:
        b = jz.read(n)
        print("\n", n, len(b))
        print("  raw:", b)

# 4) any entry with NUL or control chars in name
bad = [n for n in names if any(ord(c) < 32 for c in n)]
print("\nnames with control chars:", bad[:10])
jbad = [n for n in jnames if any(ord(c) < 32 for c in n)]
print("jar names with control chars:", jbad[:10])
