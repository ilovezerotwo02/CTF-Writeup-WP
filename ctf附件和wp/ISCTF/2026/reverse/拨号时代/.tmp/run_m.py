"""用 snapshot_hint 作为 x1 跑 0xb4，取输出当 M，再试 ENV4 解密。

线索：trace 里 lost_addr=0x20004000 / lost_bytes=16 / width=128 → 16 字节丢失的启动 SRAM
就是 x1 的 4 个 u32；rec0 的 OBS 链用 hint 当初态 20/20 全中，佐证 hint 就是真实启动态。
"""
import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from aesgcm import gcm_decrypt
from chain_all import parse_trace
from seedcross import entries
import runb4


def sha(b):
    return hashlib.sha256(b).digest()


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    es = entries()
    fw = open(os.path.join(HERE, 'apk', 'assets', 'dsp_handler.bin'), 'rb').read()
    sha_fw = sha(fw)

    for i, (cap, hint, tr, se) in enumerate(es):
        t = parse_trace(tr)
        endoff = struct.unpack_from('<I', se, 96)[0]
        sess = se[:endoff]
        nonce = se[endoff + 4:endoff + 16]
        clen = struct.unpack_from('<H', se, endoff + 16)[0]
        tag = se[endoff + 18:endoff + 34]
        ct = se[endoff + 34:endoff + 34 + clen]
        hdr18 = se[endoff:endoff + 18]
        sha_tr = sha(tr)
        sha_se = sha(sess)
        aad = sha_se + sha_tr + hdr18

        print('=== rec%d hint=%s' % (i, hint.hex()))
        try:
            w0, out40, out256, _ = runb4.run_b4(hint, sess, maxsteps=8_000_000)
        except Exception as e:
            print('   EXC', type(e).__name__, e)
            continue
        print('   0xb4 w0=%#x  out40=%s' % (w0, out40.hex()))

        cands = {
            'out40[:32]': out40[:32],
            'out40[8:40]': out40[8:40],
            'out40[4:36]': out40[4:36],
            'out40[:16]*2': out40[:16] * 2,
        }
        hits = 0
        for name, m in cands.items():
            if len(m) != 32:
                continue
            k = sha(b'DIAL4-ENVELOPE' + b'\x00' + m + t['nonce'] + sha_fw + sha_tr)
            pt = gcm_decrypt(k, nonce, aad, ct + tag)
            if pt is not None:
                hits += 1
                print('   *** HIT %s M=%s' % (name, m.hex()))
                print('       PT =', pt)
        print('   hits =', hits)


if __name__ == '__main__':
    main()
