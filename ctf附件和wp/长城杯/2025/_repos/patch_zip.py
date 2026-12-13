import struct, zipfile, urllib.request, shutil, os, zlib
url = open('cdn_url.txt').read().strip()
z = zipfile.ZipFile('att_fixed.zip')
targets = ['PWN-ram_snoop.zip', '逆向工程-babygame.zip']
raw = open('att_fixed.zip','rb').read()
buf = bytearray(raw)
for info in z.infolist():
    if info.filename not in targets: continue
    off = info.header_offset
    sig, ver, flag, method, t, d, crc, csize, usize, fnl, exl = struct.unpack('<4sHHHHHIIIHH', raw[off:off+30])
    assert sig == b'PK\x03\x04', sig
    doff = off + 30 + fnl + exl
    print(info.filename, 'dataoff', doff, 'csize', csize)
    req = urllib.request.Request(url, headers={'Range': f'bytes={doff}-{doff+csize-1}', 'User-Agent':'Mozilla/5.0'})
    data = urllib.request.urlopen(req, timeout=180).read()
    print('  got', len(data))
    assert len(data) == csize
    buf[doff:doff+csize] = data
open('att_patched.zip','wb').write(buf)
print('written att_patched.zip', len(buf))
z2 = zipfile.ZipFile('att_patched.zip')
print('testzip', z2.testzip())
