import io
import zipfile

z = zipfile.ZipFile('../拨号时代.apk')
snap = z.read('assets/pool.snapshot')
zs = zipfile.ZipFile(io.BytesIO(snap))
for n in zs.namelist():
    d = zs.read(n)
    print('====', n, len(d))
    if n.endswith(('.log', '.idx', '.cfg')):
        try:
            print(d.decode('utf-8'))
        except UnicodeDecodeError:
            print(d)
