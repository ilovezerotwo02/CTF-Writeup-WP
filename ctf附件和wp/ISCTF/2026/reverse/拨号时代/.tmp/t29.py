import re
import zipfile

z = zipfile.ZipFile('../拨号时代.apk')
for n in ('META-INF/MANIFEST.MF', 'META-INF/DIAL-CTF.SF', 'META-INF/DIAL-CTF.RSA'):
    d = z.read(n)
    print('==== %s  %d bytes' % (n, len(d)))
    try:
        print(d.decode('utf-8'))
    except Exception:
        print(d[:400].hex())
for n in ('assets/许可协议与声明.txt',):
    d = z.read(n)
    txt = d.decode('utf-8')
    print('==== %s %d chars' % (n, len(txt)))
    print(txt)
    print('HEX32+ found:', re.findall(rb'[0-9a-fA-F]{32,}', d))
