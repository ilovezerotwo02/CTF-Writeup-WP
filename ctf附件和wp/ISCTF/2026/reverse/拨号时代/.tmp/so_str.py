import re, sys
b = open('apk/lib/arm64-v8a/libdial.so', 'rb').read()
print('size', len(b))
# printable ascii runs
outs = []
for m in re.finditer(rb'[ -~]{5,}', b):
    outs.append((m.start(), m.group().decode('ascii')))
print('ascii strings:', len(outs))
kw = ['DIAL', 'ENV', 'd6', 'D6', 'envelope', 'ENVELOPE', 'gate', 'arm', 'eval', 'lua', 'Lua',
      'sha256', 'SHA256', 'gcm', 'GCM', 'aes', 'AES', 'OAEP', 'oaep', 'record', 'trace', 'capture',
      'boot', 'sram', 'SRAM', 'slot', 'keytab', 'reseed', 'flags', 'seq', 'op', 'fit', 'cal']
for off, s in outs:
    if any(k in s for k in kw):
        print('%#08x %s' % (off, s))
