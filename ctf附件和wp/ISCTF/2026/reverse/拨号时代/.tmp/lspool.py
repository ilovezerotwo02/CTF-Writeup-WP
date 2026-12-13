import hashlib
import sys
import zipfile

sys.stdout.reconfigure(encoding='utf-8')
A = r'.tmp\apk'
z = zipfile.ZipFile(A + r'\assets\pool.snapshot')
print('=== pool.snapshot ===')
for n in z.namelist():
    b = z.read(n)
    print('%-22s %6d  %s' % (n, len(b), hashlib.sha256(b).hexdigest()))

print()
print('=== assets ===')
import os
for n in sorted(os.listdir(A + r'\assets')):
    p = os.path.join(A, 'assets', n)
    if os.path.isfile(p):
        b = open(p, 'rb').read()
        print('%-26s %7d  %s' % (n, len(b), hashlib.sha256(b).hexdigest()[:32]))
