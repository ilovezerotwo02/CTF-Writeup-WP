import zipfile, sys, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
Z = r"E:\BaiduNetdiskDownload\ISCTF.zip"
z = zipfile.ZipFile(Z)
names = [n for n in z.namelist() if "jukebox_song/" in n and n.endswith(".json")]
print("count:", len(names))
rows = []
for n in sorted(names):
    d = json.loads(z.read(n).decode("utf-8"))
    rows.append((n.split("/")[-1][:-5], d.get("comparator_output"), d.get("length_in_seconds"),
                 d.get("sound_event", {}).get("sound_id"),
                 d.get("description", {}).get("fallback")))
for r in rows:
    print("  %-22s cmp=%-4s len=%-7s %-32s %s" % r)
