import struct, sys, zlib

def read_ogg_pages(data):
    pages = []
    i = 0
    while i < len(data):
        if data[i:i+4] != b'OggS':
            # scan forward
            j = data.find(b'OggS', i)
            if j < 0:
                pages.append(('TRAILING', i, len(data)-i, data[i:i+200]))
                break
            pages.append(('JUNK', i, j-i, data[i:i+200]))
            i = j
            continue
        ver = data[i+4]
        htype = data[i+5]
        gp = struct.unpack('<q', data[i+6:i+14])[0]
        serial = struct.unpack('<I', data[i+14:i+18])[0]
        seq = struct.unpack('<I', data[i+18:i+22])[0]
        crc = struct.unpack('<I', data[i+22:i+26])[0]
        nseg = data[i+26]
        segs = list(data[i+27:i+27+nseg])
        body = data[i+27+nseg:i+27+nseg+sum(segs)]
        pages.append(('PAGE', i, 27+nseg+sum(segs), dict(htype=htype, gp=gp, serial=serial, seq=seq, nseg=nseg, segs=segs), body))
        i += 27 + nseg + sum(segs)
    return pages

for path in sys.argv[1:]:
    data = open(path, 'rb').read()
    print('='*70)
    print(path, len(data))
    pages = read_ogg_pages(data)
    print('num pages', len(pages))
    kinds = {}
    for p in pages:
        kinds[p[0]] = kinds.get(p[0], 0) + 1
    print('kinds', kinds)
    for p in pages[:4]:
        if p[0] != 'PAGE':
            print(p[:3], p[3][:120]); continue
        d = p[3]; body = p[4]
        print('page seq=%d type=%d serial=%d gp=%d len=%d' % (d['seq'], d['htype'], d['serial'], d['gp'], len(body)))
        print('   body head:', body[:80])
    # last pages
    print('--- tail')
    for p in pages[-3:]:
        if p[0] != 'PAGE':
            print(p[:3], p[3][:120]); continue
        d = p[3]; body = p[4]
        print('page seq=%d type=%d gp=%d len=%d bodytail=%r' % (d['seq'], d['htype'], d['gp'], len(body), body[-60:]))
    # vorbis comment
    for p in pages:
        if p[0] == 'PAGE' and p[3]['seq'] == 1:
            body = p[4]
            print('--- comment page raw len', len(body))
            try:
                off = 7
                vlen = struct.unpack('<I', body[off:off+4])[0]; off += 4
                vendor = body[off:off+vlen].decode('utf-8', 'replace'); off += vlen
                n = struct.unpack('<I', body[off:off+4])[0]; off += 4
                print('vendor:', vendor, 'comments:', n)
                for _ in range(n):
                    l = struct.unpack('<I', body[off:off+4])[0]; off += 4
                    c = body[off:off+l]; off += l
                    print('   ', c[:300])
                print('   remaining bytes after comments:', len(body)-off, repr(body[off:off+200]))
            except Exception as e:
                print('parse err', e, body[:300])
            break
