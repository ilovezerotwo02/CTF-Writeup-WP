import struct
import io
import zipfile

z = zipfile.ZipFile('../拨号时代.apk')
zs = zipfile.ZipFile(io.BytesIO(z.read('assets/pool.snapshot')))
lua = zs.read('relay.lua')
print(lua[:40].hex(' '))
print('len', len(lua))
# brute force: find offset where a plausible source string length appears
for off in range(12, 40):
    print(off, lua[off:off + 8].hex())
