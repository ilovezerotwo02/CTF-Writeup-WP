"""用 ENV4 + AES-256-GCM 作为 oracle，穷举 M（32 字节）候选。

规格（信封接口.txt）：
  K   = SHA256(ASCII("DIAL4-ENVELOPE") | 00 | M | trace_nonce[32] | SHA256(固件) | SHA256(该条trace))
  AAD = SHA256(session[0:endoff]) | SHA256(trace) | 信封头前18字节
  ENV4 布局: "ENV4" | nonce[12] | ciphertext_length u16le | tag[16] | ciphertext
"""
import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from aesgcm import gcm_decrypt
from model93 import samp93
from chain_all import parse_trace
from seedcross import entries

M32 = 0xFFFFFFFF


def sha(b):
    return hashlib.sha256(b).digest()


def chain_final(t, st0):
    st = list(st0)
    for o in sorted(t['obs'], key=lambda x: x['rnd']):
        _, st = samp93(o['rnd'], o['stim'] & M32, st)
    return st


def st_bytes(st):
    return struct.pack('<4I', *st)


def parse_env4(se, endoff):
    tail = se[endoff:]
    assert tail[:4] == b'ENV4', tail[:4]
    nonce = tail[4:16]
    clen = struct.unpack_from('<H', tail, 16)[0]
    tag = tail[18:34]
    ct = tail[34:34 + clen]
    hdr18 = tail[:18]
    return nonce, clen, tag, ct, hdr18


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    es = entries()
    fw = open(os.path.join(HERE, 'apk', 'assets', 'dsp_handler.bin'), 'rb').read()
    sha_fw = sha(fw)
    print('SHA256(fw) =', sha_fw.hex())

    for i, (cap, hint, tr, se) in enumerate(es):
        t = parse_trace(tr)
        endoff = struct.unpack_from('<I', se, 96)[0]
        sess = se[:endoff]
        nonce, clen, tag, ct, hdr18 = parse_env4(se, endoff)
        sha_tr = sha(tr)
        sha_se = sha(sess)
        print()
        print('=== rec%d  cap=%s hint=%s' % (i, cap.hex(), hint.hex()))
        print('    endoff=%d clen=%d nonce=%s tag=%s' % (endoff, clen, nonce.hex(), tag.hex()))
        print('    trace_nonce=%s' % t['nonce'].hex())
        assert sha_tr == se[48:80], 'trace digest mismatch'

        st0 = list(struct.unpack('<4I', hint))
        fin = chain_final(t, st0)
        h16 = st_bytes(st0)
        f16 = st_bytes(fin)
        print('    hint16=%s  final16=%s' % (h16.hex(), f16.hex()))

        cands = {}
        cands['hint||final'] = h16 + f16
        cands['final||hint'] = f16 + h16
        cands['final*2'] = f16 + f16
        cands['hint*2'] = h16 + h16
        cands['sha(hint||final)'] = sha(h16 + f16)
        cands['sha(final)'] = sha(f16)
        cands['final||sha(final)'] = f16 + sha(f16)
        cands['hint||sha(hint)'] = h16 + sha(h16)
        cands['final||trace_nonce[:16]'] = f16 + t['nonce'][:16]
        cands['trace_nonce[:16]||final'] = t['nonce'][:16] + f16
        cands['final||session_nonce[:16]'] = f16 + se[16:32]
        cands['session_nonce[:16]||final'] = se[16:32] + f16
        cands['session_nonce[16:32]||final'] = se[32:48] + f16
        cands['hint||session_nonce[:16]'] = h16 + se[16:32]
        cands['session_nonce[:32]'] = se[16:48]
        cands['zero||final'] = bytes(16) + f16
        cands['final||zero'] = f16 + bytes(16)

        aad = sha_se + sha_tr + hdr18
        hits = 0
        for name, m in cands.items():
            if len(m) != 32:
                continue
            k = sha(b'DIAL4-ENVELOPE' + b'\x00' + m + t['nonce'] + sha_fw + sha_tr)
            pt = gcm_decrypt(k, nonce, aad, ct + tag)
            if pt is not None:
                hits += 1
                print('    *** HIT %s' % name)
                print('        M =', m.hex())
                print('        K =', k.hex())
                print('        PT =', pt)
        print('    hits =', hits)


if __name__ == '__main__':
    main()
