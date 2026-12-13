import hashlib
import struct

import t20

# 1. dump session record text payloads
for idx, (cid, hint, tr, se) in enumerate(t20.RECS):
    pe = struct.unpack('<I', se[96:100])[0]
    print('=== rec%d cid=%s pe=%d' % (idx, cid.hex(), pe))
    body = se[128:pe]
    # records start at offsets found by t19
    offs = [0]
    # re-scan using header rule
    i = 0
    recs = []
    while i + 8 <= len(body):
        op = body[i]
        fl = body[i + 1]
        sq = struct.unpack('<H', body[i + 2:i + 4])[0]
        w4 = struct.unpack('<I', body[i + 4:i + 8])[0]
        if op <= 1 and sq <= 7:
            recs.append((i, op, fl, sq, w4))
            i += 8
            # skip payload: unknown length; try text heuristics
            # find next plausible header
            j = i
            while j + 8 <= len(body):
                o2 = body[j]
                s2 = struct.unpack('<H', body[j + 2:j + 4])[0]
                if o2 <= 1 and s2 <= 7 and j > i:
                    break
                j += 1
            recs[-1] = (recs[-1][0], op, fl, sq, w4, body[i:j])
            i = j
        else:
            i += 1
    for r in recs:
        if len(r) == 6:
            off, op, fl, sq, w4, payload = r
            txt = ''.join(chr(c) if 32 <= c < 127 else '.' for c in payload)
            print('  off=%-4d op=%d fl=%02x seq=%d w4=%08x len=%-3d %s' % (off, op, fl, sq, w4, len(payload), txt[:100]))
