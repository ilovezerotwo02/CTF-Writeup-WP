import sys, zipfile, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
z = zipfile.ZipFile(r"E:\BaiduNetdiskDownload\ISCTF.zip")
for n in [".hmcl/hmcl.json", ".minecraft/launcher_profiles.json", ".minecraft/usercache.json", ".minecraft/versions/ISCTF/log4j2.xml"]:
    try:
        b = z.read(n)
    except Exception as e:
        print(n, "ERR", e); continue
    print("="*70); print(n, len(b))
    print(b.decode("utf-8","replace")[:3000])
print("="*70); print("options.txt")
print(z.read(".minecraft/options.txt").decode("utf-8","replace"))
