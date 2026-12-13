import sys, struct
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

def pages(path):
    d = open(path, 'rb').read()
    i = 0; out = []
    while i < len(d)-27:
        if d[i:i+4] != b'OggS':
            i += 1; continue
        ver = d[i+4]; typ = d[i+5]
        gran = struct.unpack('<Q', d[i+6:i+14])[0]
        ser = struct.unpack('<I', d[i+14:i+18])[0]
        seq = struct.unpack('<I', d[i+18:i+22])[0]
        crc = struct.unpack('<I', d[i+22:i+26])[0]
        nseg = d[i+26]
        segs = list(d[i+27:i+27+nseg])
        blen = sum(segs)
        body = d[i+27+nseg:i+27+nseg+blen]
        out.append((i, ver, typ, gran, ser, seq, nseg, blen, body))
        i = i+27+nseg+blen
    return out, len(d)

for name in ('ham', 'dystopia'):
    p = r'D:\桌面\笔记\src\isctf\misc\minecraft\assets\%s.ogg' % name
    ps, total = pages(p)
    print('\n=========== %s.ogg  total=%d  pages=%d ===========' % (name, total, len(ps)))
    for k in range(min(3, len(ps))):
        off, ver, typ, gran, ser, seq, nseg, blen, body = ps[k]
        print('\n-- page %d: off=%d type=%d gran=%d serial=%d seq=%d nseg=%d blen=%d' % (k, off, typ, gran, ser, seq, nseg, blen))
        print('   body hex (%d B): %s' % (len(body), body.hex()))
    # 最后一页
    off, ver, typ, gran, ser, seq, nseg, blen, body = ps[-1]
    print('\n-- last page: off=%d type=%d gran=%d seq=%d blen=%d  hex=%s' % (off, typ, gran, seq, blen, body[:64].hex()))
