import sys, hashlib, base64, zipfile
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
jar = r"D:\桌面\笔记\src\isctf\misc\minecraft\versions\ISCTF\ISCTF.jar"
z = zipfile.ZipFile(jar)
mf = z.read("META-INF/MANIFEST.MF").decode("utf-8", "replace")
lines = mf.split("\r\n") if "\r\n" in mf else mf.split("\n")
logical = []
for ln in lines:
    if ln.startswith(" ") and logical:
        logical[-1] += ln[1:]
    else:
        logical.append(ln)
d = {}; cur = None
for ln in logical:
    if ln.startswith("Name: "):
        cur = ln[6:].strip()
    elif ln.startswith("SHA-384-Digest: ") and cur:
        d[cur] = ln[16:].strip(); cur = None

def now(n):
    return base64.b64encode(hashlib.sha384(z.read(n)).digest()).decode()

print("=== end.txt ===")
print("  now :", now("assets/minecraft/texts/end.txt"))
print("  mf  :", d["assets/minecraft/texts/end.txt"])
print("  MATCH:", now("assets/minecraft/texts/end.txt") == d["assets/minecraft/texts/end.txt"])
print()
print("=== en_us.json ===")
n = "assets/minecraft/lang/en_us.json"
print("  in mf:", n in d, " MATCH:", now(n) == d.get(n))
print()
print("=== zh_cn / sounds.json（jar 内是否存在）===")
for n in ("assets/minecraft/lang/zh_cn.json", "assets/minecraft/sounds.json"):
    print("  ", n, "in jar:", n in z.namelist())
print()
print("=== jar 内全部 jukebox_song/*.json ===")
for x in sorted(z.namelist()):
    if "jukebox_song" in x:
        print("   %-60s %d B" % (x, z.getinfo(x).file_size))
print()
print("=== jar 内 texts/ 全部 ===")
for x in sorted(z.namelist()):
    if x.startswith("assets/minecraft/texts/"):
        print("   %-60s %d B" % (x, z.getinfo(x).file_size))
z.close()
