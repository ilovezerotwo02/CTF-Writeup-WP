import sys, os, zipfile, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.abspath(__file__))
JAR = os.path.join(ROOT, "versions", "ISCTF", "ISCTF.jar")

z = zipfile.ZipFile(JAR)
names = [n for n in z.namelist()
         if n.startswith("data/minecraft/jukebox_song/") and n.endswith(".json")]
rows = []
for n in sorted(names):
    txt = z.read(n).decode("utf-8")
    try:
        d = json.loads(txt)
    except Exception as e:
        print("ERR", n, e)
        continue
    if not isinstance(d, dict):
        print("NOTDICT", n, repr(d)[:80])
        continue
    se = d.get("sound_event")
    if isinstance(se, dict):
        sid = se.get("sound_id", "?")
    else:
        sid = repr(se)
    rows.append((os.path.basename(n), d.get("comparator_output"),
                 d.get("length_in_seconds"), sid))

print("%-24s %-6s %-8s %s" % ("song", "comp", "length", "sound_event"))
for r in sorted(rows, key=lambda x: (x[1] if isinstance(x[1], int) else -1)):
    print("%-24s %-6s %-8s %s" % r)

vals = [r[1] for r in rows if isinstance(r[1], int)]
print("\ncomparator_output sorted:", sorted(vals))
print("count:", len(rows))
print("duplicates:", sorted({v for v in vals if vals.count(v) > 1}))
