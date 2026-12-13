import io
import re
import zipfile

z = zipfile.ZipFile('../拨号时代.apk')
snap = z.read('assets/pool.snapshot')
zs = zipfile.ZipFile(io.BytesIO(snap))
lua = zs.read('relay.lua')
print('relay.lua len', len(lua))
print(lua[:64].hex())
for m in re.finditer(rb'[\x20-\x7e]{3,}', lua):
    print(repr(m.group()))
