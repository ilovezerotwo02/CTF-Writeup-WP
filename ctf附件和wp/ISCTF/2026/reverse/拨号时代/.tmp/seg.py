"""从 session 原始字节直接定位 6 条记录的头部，读出真实的 V（记录总长）。

记录头 8 字节：type(1) flag(1) seal(u16le) u32(le)
已知 payload 起始 0x80，endoff 399 → payload 271 字节。
"""
import os
import struct
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
SD = open(os.path.join(HERE, 'apk', 'assets', 'backup_session.bin'), 'rb').read()


def entries():
    n = struct.unpack_from('<I', SD, 8)[0]
    p, out = 12, []
    for _ in range(n):
        cap = SD[p:p + 16]; hint = SD[p + 16:p + 32]
        tl, sl = struct.unpack_from('<II', SD, p + 32)
        p += 40
        tr = SD[p:p + tl]; p += tl
        se = SD[p:p + sl]; p += sl
        out.append((cap, hint, tr, se))
    return out


def solve_shift(seal):
    w10 = (seal * 0x843) >> 16
    w15 = (seal - w10) & 0xFFFE
    w10 = w10 + (w15 >> 1)
    w10 = seal + (w10 >> 4)
    return (~w10) & 31


def main():
    for ei, (cap, hint, tr, se) in enumerate(entries()):
        endoff = struct.unpack_from('<I', se, 96)[0]
        body = se[0x80:endoff]
        print('=== entry%d payload=%d' % (ei, len(body)))
        # 贪心：每条读头 8 字节，试 V 从 6..0x1000，找下一条头满足约束
        # 约束：next.type<=1。先用「所有 V 之和 == len(body)」回溯。
        n = 6
        best = None

        def dfs(idx, pos, acc):
            nonlocal best
            if best is not None:
                return
            if idx == n:
                if pos == len(body):
                    best = list(acc)
                return
            if pos + 8 > len(body):
                return
            typ = body[pos]; flag = body[pos + 1]
            seal = struct.unpack_from('<H', body, pos + 2)[0]
            u = struct.unpack_from('<I', body, pos + 4)[0]
            if typ > 1:
                return
            remain = len(body) - pos
            left = n - idx - 1
            lo = 8 + 6 * 0
            for V in range(6, min(0x1001, remain + 1)):
                if remain - V < left * 6:
                    continue
                if remain - V > left * 0x1000:
                    continue
                if idx + 1 < n:
                    npos = pos + V
                    if npos + 8 <= len(body):
                        nt = body[npos]
                        if nt > 1:
                            continue
                acc.append((typ, flag, seal, u, V))
                dfs(idx + 1, pos + V, acc)
                acc.pop()
                if best is not None:
                    return

        dfs(0, 0, [])
        if best:
            print('  FOUND 6 records (V sum=%d)' % sum(r[4] for r in best))
            pos = 0
            for (typ, flag, seal, u, V) in best:
                print('   @0x%03x t=%d f=0x%02x seal=0x%04x u=%08x V=%3d shift=%2d data=%s' %
                      (0x80 + pos, typ, flag, seal, u, V, solve_shift(seal),
                       body[pos + 8:pos + V].hex()))
                pos += V
        else:
            print('  no 6-record split')


if __name__ == '__main__':
    main()
