"""按《信封接口.txt》逐字实现 ENV4 解密，穷举 M 候选 + AAD/K 变体。

ENV4 尾部布局（文档口径，已用字节核对）：
  "ENV4" | nonce[12] | ctlen u16le | tag[16] | ciphertext[ctlen]
K  = SHA256("DIAL4-ENVELOPE" | 00 | M | trace_nonce[32] | SHA256(fw) | SHA256(trace))
AAD= SHA256(session[:endoff]) | SHA256(trace) | 信封头前 18 字节
"""
import hashlib
import os
import struct
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from aesgcm import gcm_decrypt

SD = open(os.path.join(HERE, 'apk', 'assets', 'backup_session.bin'), 'rb').read()
FW = open(os.path.join(HERE, 'apk', 'assets', 'dsp_handler.bin'), 'rb').read()
DT = open(os.path.join(HERE, 'apk', 'assets', 'diagnostic_trace.bin'), 'rb').read()
SK = bytes.fromhex('bc7d912e32bd09e77b2caeaf3825eb4bcbe947e955d4b2f85ea681d77c373cda')
SHA = lambda b: hashlib.sha256(b).digest()
FW_H = SHA(FW)


def entries():
    n = struct.unpack_from('<I', SD, 8)[0]
    p, out = 12, []
    for _ in range(n):
        cap = SD[p:p + 16]
        hint = SD[p + 16:p + 32]
        tl, sl = struct.unpack_from('<II', SD, p + 32)
        p += 40
        tr = SD[p:p + tl]
        p += tl
        se = SD[p:p + sl]
        p += sl
        out.append((cap, hint, tr, se))
    return out


def parse_env(tail):
    assert tail[:4] == b'ENV4', tail[:4]
    nonce = tail[4:16]
    ctlen = struct.unpack_from('<H', tail, 16)[0]
    tag = tail[18:34]
    ct = tail[34:34 + ctlen]
    return nonce, ctlen, tag, ct


def main():
    es = entries()
    cands = []
    def add(name, b):
        if isinstance(b, str):
            b = b.encode()
        b = bytes(b)
        if len(b) == 32:
            cands.append((name, b))

    add('zero32', bytes(32))
    add('session.key', SK)
    add('sha_trace0', SHA(es[0][2]))
    add('sha_fw', FW_H)
    add('sha_dt', SHA(DT))
    add('sha_session0', SHA(es[0][3]))
    for i, (cap, hint, tr, se) in enumerate(es):
        add('cap%d+hint%d' % (i, i), cap + hint)
        add('hint%d+cap%d' % (i, i), hint + cap)
        add('hint%d*2' % i, hint * 2)
        add('cap%d*2' % i, cap * 2)
        add('trnonce%d' % i, tr[32:64])
        add('sessnonce%d' % i, se[16:48])
        add('sha_tr%d' % i, SHA(tr))
        add('sha_se%d' % i, SHA(se[:399]))
        add('se80_160_%d' % i, se[0x80:0xa0])
        add('selast32_%d' % i, se[399:431])
    add('sha_dt+zero', SHA(DT)[:32])
    add('dtpad', (DT + bytes(32))[:32])

    hits = 0
    for ei, (cap, hint, tr, se) in enumerate(es):
        endoff = struct.unpack_from('<I', se, 96)[0]
        tail = se[endoff:]
        nonce, ctlen, tag, ct = parse_env(tail)
        trnonce = tr[32:64]
        sh_tr = SHA(tr)
        sh_sess = SHA(se[:endoff])
        hdr18 = tail[:18]
        aads = {
            'sess+tr+hdr': sh_sess + sh_tr + hdr18,
            'sess+hdr': sh_sess + hdr18,
            'tr+hdr': sh_tr + hdr18,
            'hdr': hdr18,
            'sess+tr': sh_sess + sh_tr,
            'tr+sess+hdr': sh_tr + sh_sess + hdr18,
        }
        for cn, M in cands:
            for sep in (b'\x00', b''):
                k = SHA(b'DIAL4-ENVELOPE' + sep + M + trnonce + FW_H + sh_tr)
                for an, aad in aads.items():
                    for nn, nc in (('tailnonce', nonce),):
                        pt = gcm_decrypt(k, nc, aad, ct + tag)
                        if pt is not None:
                            hits += 1
                            print('HIT entry%d M=%s sep=%r aad=%s' % (ei, cn, sep, an))
                            print(pt[:400])
        print('entry%d done ctlen=%d tail=%d' % (ei, ctlen, len(tail)))
    print('total hits', hits)


if __name__ == '__main__':
    main()
