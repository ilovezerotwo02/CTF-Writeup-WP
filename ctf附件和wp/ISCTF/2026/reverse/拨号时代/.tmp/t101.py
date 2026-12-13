import struct, zipfile
apk = zipfile.ZipFile('../拨号时代.apk')
arch = apk.read('assets/backup_session.bin'); diag = apk.read('assets/diagnostic_trace.bin')
n = struct.unpack_from('<I', arch, 8)[0]; off = 12; RECS = []
for _ in range(n):
    cid = arch[off:off+16]; hint = arch[off+16:off+32]
    tl, sl = struct.unpack_from('<II', arch, off+32)
    tr = arch[off+40:off+40+tl]; se = arch[off+40+tl:off+40+tl+sl]
    off += 40 + tl + sl; RECS.append((cid, hint, tr, se))
for k, (cid, hint, tr, se) in enumerate(RECS):
    pe = struct.unpack_from('<I', se, 96)[0]
    print('rec%d cid=%s hint=%s pe=%d' % (k, cid.hex(), hint.hex(), pe))
    print('  se[96:128] =', se[96:128].hex(), struct.unpack('<8I', se[96:128]))
    print('  se[0:16]   =', se[0:16].hex())
    print('  tr[64:128] =', tr[64:128].hex())
    print('  tr[0:32]   =', tr[0:32].hex())
print('diag =', diag.hex())
