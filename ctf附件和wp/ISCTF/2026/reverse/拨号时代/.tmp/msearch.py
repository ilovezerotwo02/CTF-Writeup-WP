"""宽搜 M：从已 20/20 验证的 0x93 链与其它派生量里生成候选，用 GCM 标签当 oracle。"""
import hashlib
import itertools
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


def pack4(st):
    return struct.pack('<4I', *[x & M32 for x in st])


def chain(t, st0):
    """返回 (samples, states)，states[i] 是第 i 轮**之后**的状态。"""
    st = list(st0)
    samples = []
    states = []
    for o in sorted(t['obs'], key=lambda x: x['rnd']):
        out, st = samp93(o['rnd'], o['stim'] & M32, st)
        samples.append(out)
        states.append(list(st))
    return samples, states


def add(cands, name, b):
    if isinstance(b, (bytes, bytearray)) and len(b) == 32:
        cands[name] = bytes(b)


def build_cands(t, hint, samples, states):
    c = {}
    sbytes = b''.join(struct.pack('<H', s) for s in samples)      # 40B
    sbytes_be = b''.join(struct.pack('>H', s) for s in samples)
    st0 = pack4(struct.unpack('<4I', hint))
    fin = pack4(states[-1])

    add(c, 'samples_le[0:32]', sbytes[0:32])
    add(c, 'samples_le[8:40]', sbytes[8:40])
    add(c, 'samples_le[4:36]', sbytes[4:36])
    add(c, 'samples_be[0:32]', sbytes_be[0:32])
    add(c, 'samples_be[8:40]', sbytes_be[8:40])

    # 每轮状态两两拼接
    for i in range(len(states) - 1):
        add(c, 'state%d+state%d' % (i, i + 1), pack4(states[i]) + pack4(states[i + 1]))
    for i in range(len(states)):
        add(c, 'state%d+hint' % i, pack4(states[i]) + st0)
        add(c, 'hint+state%d' % i, st0 + pack4(states[i]))

    add(c, 'hint+final', st0 + fin)
    add(c, 'final+hint', fin + st0)
    add(c, 'final+final', fin + fin)
    add(c, 'sha(hint+final)', sha(st0 + fin))
    add(c, 'sha(final+hint)', sha(fin + st0))
    add(c, 'sha(samples)', sha(sbytes))
    add(c, 'sha(hint)', sha(st0))
    add(c, 'sha(final)', sha(fin))
    add(c, 'final+sha(final)', fin + sha(fin))
    add(c, 'hint+sha(hint)', st0 + sha(st0))
    add(c, 'sha(hint)+sha(final)', sha(st0) + sha(fin))

    # 20 个样本的奇数位/偶数位
    add(c, 'samples_even', b''.join(struct.pack('<H', samples[i]) for i in range(0, 20, 2))[:32])
    add(c, 'samples_odd', b''.join(struct.pack('<H', samples[i]) for i in range(1, 20, 2))[:32])

    # trace nonce / session nonce 组合
    add(c, 'trnonce[:16]+final', t['nonce'][:16] + fin)
    add(c, 'final+trnonce[:16]', fin + t['nonce'][:16])
    add(c, 'trnonce[:32]', t['nonce'][:32])
    return c


def try_decrypt(t, se, endoff, m, keyspec):
    nonce = se[endoff + 4:endoff + 16]
    clen = struct.unpack_from('<H', se, endoff + 16)[0]
    tag = se[endoff + 18:endoff + 34]
    ct = se[endoff + 34:endoff + 34 + clen]
    sha_tr = sha(t['_tr'])
    sha_se = sha(se[:endoff])
    sha_fw = t['_sha_fw']
    domain = b'DIAL4-ENVELOPE'
    variants = {
        'A': domain + b'\x00' + m + t['nonce'] + sha_fw + sha_tr,
        'B': domain + b'\x00' + m + t['nonce'] + sha_tr + sha_fw,
        'C': domain + m + t['nonce'] + sha_fw + sha_tr,
        'D': domain + b'\x00' + m + sha_fw + sha_tr,
        'E': domain + b'\x00' + m + t['nonce'] + sha_fw,
    }
    aads = {
        'aad1': sha_se + sha_tr + se[endoff:endoff + 18],
        'aad2': sha_se + sha_tr,
        'aad3': sha_tr + sha_se + se[endoff:endoff + 18],
        'aad4': se[endoff:endoff + 18] + sha_se + sha_tr,
    }
    for vn, data in variants.items():
        k = sha(data)
        for an, aad in aads.items():
            pt = gcm_decrypt(k, nonce, aad, ct + tag)
            if pt is not None:
                return (vn, an, k, pt)
    return None


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    es = entries()
    fw = open(os.path.join(HERE, 'apk', 'assets', 'dsp_handler.bin'), 'rb').read()
    sha_fw = sha(fw)
    total = 0
    for i, (cap, hint, tr, se) in enumerate(es):
        t = parse_trace(tr)
        t['_tr'] = tr
        t['_sha_fw'] = sha_fw
        endoff = struct.unpack_from('<I', se, 96)[0]
        samples, states = chain(t, struct.unpack('<4I', hint))
        cands = build_cands(t, hint, samples, states)
        print('=== rec%d  candidates=%d' % (i, len(cands)))
        for name, m in cands.items():
            total += 1
            r = try_decrypt(t, se, endoff, m, None)
            if r:
                print('   *** HIT %s variant=%s aad=%s' % (name, r[0], r[1]))
                print('       M =', m.hex())
                print('       K =', r[2].hex())
                print('       PT =', r[3])
        print('   done, total tried=%d' % total)


if __name__ == '__main__':
    main()
