"""大范围扫 M 候选：把 0x93 链沿途所有状态都拿来构造 M，逐个试 ENV4 的 GCM tag。"""
import hashlib
import itertools
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import cal93
from chain_all import parse_trace, build_seq
from model93 import samp93
from aesgcm import gcm_decrypt

M32 = 0xFFFFFFFF


def entries_raw():
    """从 backup_session.bin 直接切出 cap/hint/trace/session。"""
    d = open(cal93.SD, 'rb').read()
    n = struct.unpack_from('<I', d, 8)[0]
    out = []
    off = 12
    for i in range(n):
        cap = d[off:off + 16]
        hint = d[off + 16:off + 32]
        tl, sl = struct.unpack_from('<2I', d, off + 32)
        tr = d[off + 40:off + 40 + tl]
        se = d[off + 40 + tl:off + 40 + tl + sl]
        out.append(dict(cap=cap, hint=hint, trace=tr, sess=se))
        off += 40 + tl + sl
    return out


def chain_states(ent):
    """返回沿途所有 16 字节状态（含起点）与 OBS 采样值序列。"""
    t = parse_trace(ent['trace'])
    seq = build_seq(t, 'round')
    st = list(struct.unpack('<4I', ent['hint']))
    states = [b''.join(struct.pack('<I', x) for x in st)]
    outs = []
    for kind, rnd, word, port, cap, idx in seq:
        out, st = samp93(rnd, word, st)
        outs.append(out)
        states.append(b''.join(struct.pack('<I', x) for x in st))
    return t, states, outs


def env4_of(ent):
    se = ent['sess']
    endoff = struct.unpack_from('<I', se, 96)[0]
    tail = se[endoff:]
    assert tail[:4] == b'ENV4', tail[:8]
    nonce = tail[4:16]
    tag = tail[16:32]
    clen = struct.unpack_from('<H', tail, 32)[0]
    ct = tail[34:34 + clen]
    return se, endoff, nonce, tag, ct


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    es = entries_raw()
    fw = open(cal93.FW, 'rb').read()
    sha_fw = hashlib.sha256(fw).digest()
    bundle = hashlib.sha256(b'').digest()

    tried = 0
    hits = 0
    for ri, ent in enumerate(es):
        t, states, outs = chain_states(ent)
        se, endoff, nonce, tag, ct = env4_of(ent)
        sha_tr = hashlib.sha256(ent['trace']).digest()
        sha_se = hashlib.sha256(se[:endoff]).digest()
        hdr18 = (b'ENV4' + nonce + tag + struct.pack('<H', len(ct)))[:18]

        # M 候选池
        Mc = {}
        for i, s in enumerate(states):
            Mc['st%d' % i] = s
        for i in range(len(states) - 1):
            Mc['st%d+st%d' % (i, i + 1)] = states[i] + states[i + 1]
            Mc['st%d+st%d_rev' % (i, i + 1)] = states[i + 1] + states[i]
        for i, s in enumerate(states):
            Mc['sha(st%d)' % i] = hashlib.sha256(s).digest()
            Mc['st%d*2' % i] = s + s
        # 采样值拼装
        Mc['outs_le'] = b''.join(struct.pack('<H', o) for o in outs)
        Mc['outs_be'] = b''.join(struct.pack('>H', o) for o in outs)
        Mc['outs_le32'] = Mc['outs_le'][:32]
        Mc['outs_be32'] = Mc['outs_be'][:32]
        Mc['sha(outs_le)'] = hashlib.sha256(Mc['outs_le']).digest()
        Mc['cap'] = ent['cap']
        Mc['hint'] = ent['hint']
        Mc['hint+stN'] = ent['hint'] + states[-1]
        Mc['stN+hint'] = states[-1] + ent['hint']

        # 只保留 32 字节的（也试全部长度）
        for mname, m in Mc.items():
            for kver in range(4):
                if kver == 0:
                    K = hashlib.sha256(b'DIAL4-ENVELOPE\x00' + m + t['nonce'] + sha_fw + sha_tr).digest()
                elif kver == 1:
                    K = hashlib.sha256(b'DIAL4-ENVELOPE\x00' + m + t['nonce'] + sha_fw + sha_tr + b'').digest()
                elif kver == 2:
                    K = hashlib.sha256(b'DIAL4-ENVELOPE' + m + t['nonce'] + sha_fw + sha_tr).digest()
                else:
                    K = hashlib.sha256(b'DIAL4-ENVELOPE\x00' + m[0:32] + t['nonce'] + sha_fw + sha_tr).digest()
                for aver in range(4):
                    if aver == 0:
                        aad = hashlib.sha256(sha_se + sha_tr + hdr18).digest()
                    elif aver == 1:
                        aad = sha_se + sha_tr + hdr18
                    elif aver == 2:
                        aad = hashlib.sha256(se[:endoff] + ent['trace'] + hdr18).digest()
                    else:
                        aad = hashlib.sha256(se[:endoff]).digest() + sha_tr + hdr18
                    tried += 1
                    pt = gcm_decrypt(K, nonce, aad, ct + tag)
                    if pt:
                        hits += 1
                        print('*** HIT rec%d M=%s kver=%d aver=%d' % (ri, mname, kver, aver))
                        print('    ', pt[:400])
        print('rec%d done, tried=%d hits=%d  (hint=%s)' % (ri, tried, hits, ent['hint'].hex()))

    print('\ntotal tried=%d hits=%d' % (tried, hits))


if __name__ == '__main__':
    main()
