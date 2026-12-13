import re
b = open('apk/lib/arm64-v8a/libdial.so', 'rb').read()
for m in re.finditer(rb'[ -~]{4,}', b):
    off = m.start(); s = m.group().decode('ascii')
    if off > 0x7000 and not any(c in s for c in ('lua', 'Lua', 'invalid', 'error', 'attempt', 'expected',
        'stack', 'function', 'coroutine', 'string', 'table', 'metamethod', 'upvalue', 'constant')):
        print('%#08x %s' % (off, s))
