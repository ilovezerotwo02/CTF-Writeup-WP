import re
import zipfile

z = zipfile.ZipFile('../拨号时代.apk')
dex = z.read('classes.dex')
# collect printable ascii runs from dex
strs = re.findall(rb'[\x20-\x7e]{4,}', dex)
seen = set()
for s in strs:
    t = s.decode('ascii')
    if t in seen:
        continue
    seen.add(t)
    if len(t) >= 32 or 'D6' in t or 'arch' in t.lower() or 'index' in t.lower():
        print(repr(t))
