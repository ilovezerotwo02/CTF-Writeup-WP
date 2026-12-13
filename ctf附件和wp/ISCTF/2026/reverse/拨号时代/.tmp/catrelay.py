import sys
import zipfile

sys.stdout.reconfigure(encoding='utf-8')
z = zipfile.ZipFile(r'.tmp\apk\assets\pool.snapshot')
b = z.read('relay.lua')
print('len', len(b), 'head', b[:16].hex())
sk = z.read('session.key')
print('session.key repr:', repr(sk))
try:
    print('as text:')
    print(b.decode('utf-8'))
except Exception as e:
    print('not utf8:', e)
