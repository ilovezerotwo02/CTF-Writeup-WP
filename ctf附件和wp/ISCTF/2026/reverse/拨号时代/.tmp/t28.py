import zipfile

z = zipfile.ZipFile('apk/assets/pool.snapshot')
print(z.namelist())
for n in z.namelist():
    d = z.read(n)
    print('==== %s %d' % (n, len(d)))
    if n.endswith('.log') or n.endswith('.idx') or n.endswith('.cfg'):
        try:
            print(d.decode('utf-8', 'replace'))
        except Exception as e:
            print(e)
    else:
        print(d[:80].hex())
open('pool_envelope.bin', 'wb').write(z.read('envelope.d6o1'))
open('pool_session.key', 'wb').write(z.read('session.key'))
print('==== envelope.d6o1 hex')
d = z.read('envelope.d6o1')
print(d.hex())
