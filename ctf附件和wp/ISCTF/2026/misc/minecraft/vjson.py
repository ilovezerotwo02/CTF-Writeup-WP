import zipfile, sys, json, re
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
Z = r"E:\BaiduNetdiskDownload\ISCTF.zip"
z = zipfile.ZipFile(Z)

for name in [".minecraft/versions/ISCTF/ISCTF.json"]:
    d = z.read(name)
    print("===", name, len(d), "B ===")
    print("ISCTF{:", d.count(b"ISCTF{"))
    print("flag:", d.count(b"flag"), " flag{:", d.count(b"flag{"))
    print("ConGratu:", d.count(b"ConGratu"), " Your_Own:", d.count(b"Your_Own"))
    txt = d.decode("utf-8", "replace")
    for k in ("ISCTF", "flag"):
        for m in re.finditer(k, txt):
            s = max(0, m.start()-90); e = min(len(txt), m.end()+90)
            print("  [%s @%d] ...%s..." % (k, m.start(), txt[s:e].replace("\n", " ")))
    # 全部字符串字面量里的非 URL 异常项
    j = json.loads(txt)
    print("  keys:", list(j.keys()))
    print("  id:", j.get("id"), " mainClass:", j.get("mainClass"))
    print("  libraries:", len(j.get("libraries", [])))
    hosts = set()
    for lib in j.get("libraries", []):
        u = lib.get("downloads", {}).get("artifact", {}).get("url", "")
        if u:
            hosts.add(u.split("/")[2])
    print("  download hosts:", sorted(hosts))
