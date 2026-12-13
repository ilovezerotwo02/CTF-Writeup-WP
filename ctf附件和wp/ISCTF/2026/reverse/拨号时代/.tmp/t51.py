import io
import zipfile

apk = zipfile.ZipFile('../拨号时代.apk')
zs = zipfile.ZipFile(io.BytesIO(apk.read('assets/pool.snapshot')))
for n in zs.namelist():
    d = zs.read(n)
    print('===', n, len(d))
    if n.endswith(('.txt', '.log', '.idx', '.cfg', '.key')):
        print(d.decode('utf-8', 'replace'))
    else:
        print('hex', d[:64].hex())
