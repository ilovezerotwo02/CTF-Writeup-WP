"""解析 backup_session.bin 里每条 session 的 6 条 record：type(1) flag(1) len(u16le) data[len]。"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cal93


def parse_session(se):
    endoff = struct.unpack_from('<I', se, 96)[0]
    print('  endoff=%d  cnt=%d  steps=%d' % (endoff, struct.unpack_from('<I', se, 8)[0],
                                             struct.unpack_from('<I', se, 12)[0]))
    print('  nonce=%s' % se[16:48].hex())
    p = 128
    i = 0
    recs = []
    while p + 4 <= endoff:
        typ, flag = se[p], se[p + 1]
        ln = struct.unpack_from('<H', se, p + 2)[0]
        data = se[p + 4:p + 4 + ln]
        if len(data) < ln:
            print('   rec%d TRUNCATED need %d got %d' % (i, ln, len(data)))
            break
        recs.append((typ, flag, ln, data))
        print('   rec%d type=%d flag=%#04x len=%d data=%s' % (i, typ, flag, ln, data.hex()))
        p += 4 + ln
        i += 1
    print('  parsed %d records, consumed %d of %d payload bytes' % (len(recs), p - 128, endoff - 128))
    return recs


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for n in range(3):
        tr, se = cal93.load_rec(n)
        print('=== entry %d ===' % n)
        print('  trace nonce=%s' % tr[32:64].hex())
        parse_session(se)
        print()
