import sys, zipfile, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
OUT = open(r"D:\桌面\笔记\src\isctf\misc\minecraft\allfiles.txt", "w", encoding="utf-8")
def P(*a):
    s = " ".join(str(x) for x in a); print(s); OUT.write(s + "\n"); OUT.flush()

ZIP = r"E:\BaiduNetdiskDownload\ISCTF.zip"
z = zipfile.ZipFile(ZIP)

P("=== ALL entries NOT under .minecraft/assets/ and NOT under .minecraft/libraries/ ===")
for i in z.infolist():
    n = i.filename
    if n.startswith(".minecraft/assets/"): continue
    if n.startswith(".minecraft/libraries/"): continue
    if "natives-windows" in n: continue
    P("  %-95s %10d  %s" % (n, i.file_size, i.date_time))

P("\n=== ISCTF.json : patches / arguments / downloads ===")
d = json.loads(z.read(".minecraft/versions/ISCTF/ISCTF.json").decode("utf-8"))
P("patches:", json.dumps(d.get("patches"), ensure_ascii=False)[:2000])
P("arguments keys:", list(d.get("arguments", {}).keys()))
P("arguments.game:", json.dumps(d.get("arguments", {}).get("game"), ensure_ascii=False)[:1500])
P("arguments.jvm:", json.dumps(d.get("arguments", {}).get("jvm"), ensure_ascii=False)[:800])
P("downloads:", json.dumps(d.get("downloads"), ensure_ascii=False)[:800])
P("root:", json.dumps(d.get("root"), ensure_ascii=False)[:400])
P("time:", d.get("time"), "releaseTime:", d.get("releaseTime"))
P("logging:", json.dumps(d.get("logging"), ensure_ascii=False)[:400])
OUT.close()
print("done")
