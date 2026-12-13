import io
import struct
import zipfile

apk = zipfile.ZipFile('../拨号时代.apk')
zs = zipfile.ZipFile(io.BytesIO(apk.read('assets/pool.snapshot')))
d = zs.read('relay.lua')
print('len', len(d))
for i in range(0, 96, 8):
    print('%3d' % i, d[i:i + 8].hex(), d[i:i + 8])
print()
print('sig', d[0:4], 'ver', d[4], 'fmt', d[5], 'data', d[6:12])
print('sizes', d[12], d[13], d[14])
print('int', struct.unpack_from('<q', d, 15)[0])
print('num', struct.unpack_from('<d', d, 23)[0])
print('after header, p=31:', d[31:41].hex())
