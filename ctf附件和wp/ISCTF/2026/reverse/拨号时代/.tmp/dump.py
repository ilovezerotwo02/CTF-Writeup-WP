import struct

sd = open('apk/assets/backup_session.bin', 'rb').read()
off = 12
recs = []
for i in range(3):
    cid = sd[off:off + 16]
    hint = sd[off + 16:off + 32]
    tl, sl = struct.unpack('<II', sd[off + 32:off + 40])
    off += 40
    tr = sd[off:off + tl]
    off += tl
    se = sd[off:off + sl]
    off += sl
    recs.append((cid, hint, tr, se))


def hd(b, base=0):
    for i in range(0, len(b), 16):
        ch = b[i:i + 16]
        print('%04x  %-48s %s' % (base + i, ' '.join('%02x' % c for c in ch),
                                  ''.join(chr(c) if 32 <= c < 127 else '.' for c in ch)))


for ri, (cid, hint, tr, se) in enumerate(recs):
    pe = struct.unpack('<I', se[96:100])[0]
    print('==== rec', ri, 'payload_end', pe)
    hd(se[128:pe], 128)
    print('---- tail', pe)
    hd(se[pe:], pe)
    print()
