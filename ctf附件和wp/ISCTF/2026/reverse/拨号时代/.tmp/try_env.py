"""ENV4 解密：按 信封接口.txt 契约，扫 M 候选 + AAD 变体。"""
import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding='utf-8')

import aesgcm

APK = os.path.join(HERE, 'apk', 'assets')
SD = open(os.path.join(APK, 'backup_session.bin'), 'rb').read()
FW = open(os.path.join(APK, 'dsp_handler.bin'), 'rb').read()
DT = open(os.path.join(APK, 'diagnostic_trace.bin'), 'rb').read()

SHA = lambda b: hashlib.sha256(b).digest()
FW_SHA = SHA(FW)
DT_SHA = SHA(DT)


def entries():
    n = struct.unpack_from('<I', SD, 8)[0]
    p = 12
    out = []
    for _ in range(n):
        cap = SD[p:p + 16]
        hint = SD[p + 16:p + 32]
        tl, sl = struct.unpack_from('<II', SD, p + 32)
        p += 40
        trace = SD[p:p + tl]; p += tl
        sess = SD[p:p + sl]; p += sl
        out.append((cap, hint, trace, sess))
    return out


def env_of(sess):
    endoff = struct.unpack_from('<I', sess, 96)[0]
    tail = sess[endoff:]
    assert tail[:4] == b'ENV4', tail[:4]
    return endoff, tail


def parse_env_variants(tail):
    """返回 [(name, nonce, tag, ct)]，覆盖两种字段顺序。"""
    v = []
    # 变体 A: ENV4 | nonce12 | tag16 | u16 clen | ct
    n = tail[4:16]; tg = tail[16:32]; cl = struct.unpack_from('<H', tail, 32)[0]
    v.append(('A nonce12|tag16|len', n, tg, tail[34:34 + cl]))
    # 变体 B: ENV4 | nonce12 | u16 clen | tag16 | ct
    n = tail[4:16]; cl = struct.unpack_from('<H', tail, 16)[0]
    tg = tail[18:34]
    v.append(('B nonce12|len|tag', n, tg, tail[34:34 + cl]))
    # 变体 C: ENV4 | u16 clen | nonce12 | tag16 | ct
    cl = struct.unpack_from('<H', tail, 4)[0]
    n = tail[6:18]; tg = tail[18:34]
    v.append(('C len|nonce12|tag', n, tg, tail[34:34 + cl]))
    return v


def mk_m_candidates(cap, hint, trace, sess):
    s32 = sess[16:48]
    t32 = trace[32:64]
    endoff = struct.unpack_from('<I', sess, 96)[0]
    c = {}
    c['zero32'] = b'\x00' * 32
    c['hint16*2'] = hint + hint
    c['hint16+z16'] = hint + b'\x00' * 16
    c['cap16*2'] = cap + cap
    c['cap16+z16'] = cap + b'\x00' * 16
    c['sessnonce32'] = s32
    c['tracenonce32'] = t32
    c['sha(sess)'] = SHA(sess)
    c['sha(sess[:endoff])'] = SHA(sess[:endoff])
    c['sha(trace)'] = SHA(trace)
    c['sha(fw)'] = FW_SHA
    c['sha(dt)'] = DT_SHA
    c['sha(cap+hint)'] = SHA(cap + hint)
    c['sha(hint+sessnonce)'] = SHA(hint + s32)
    c['sha(trace+cap)'] = SHA(trace + cap)
    c['sha(SD[0:12])'] = SHA(SD[:12])
    c['sha(pool.snapshot)'] = SHA(open(os.path.join(APK, 'pool.snapshot'), 'rb').read())
    sk = open(os.path.join(HERE, 'session_key.bin'), 'rb').read() if os.path.exists(
        os.path.join(HERE, 'session_key.bin')) else None
    if sk:
        c['session.key'] = sk
    return c


def main():
    es = entries()
    print('entries', len(es), 'fw_sha', FW_SHA.hex(), 'dt_sha', DT_SHA.hex()[:16])
    # 从 pool.snapshot 取 session.key
    import io
    import zipfile
    z = zipfile.ZipFile(io.BytesIO(open(os.path.join(APK, 'pool.snapshot'), 'rb').read()))
    sk_hex = z.read('session.key').decode().strip()
    sk = bytes.fromhex(sk_hex)
    envd6 = z.read('envelope.d6o1')
    print('session.key', len(sk), 'env d6o1', len(envd6), envd6[:5])

    hits = 0
    for ei, (cap, hint, trace, sess) in enumerate(es):
        endoff, tail = env_of(sess)
        for vname, nonce, tag, ct in parse_env_variants(tail):
            if len(ct) < 8:
                print('  entry%d %s ct too short %d' % (ei, vname, len(ct)))
                continue
            hdr18 = tail[:18]
            aads = {
                'A1': SHA(sess[:endoff]) + SHA(trace) + hdr18,
                'A2': SHA(sess[:endoff]) + SHA(trace),
                'A3': SHA(sess[:endoff]) + SHA(trace) + tail[:4],
                'A4': hdr18,
            }
            ms = mk_m_candidates(cap, hint, trace, sess)
            ms['session.key'] = sk
            ms['sha(session.key)'] = SHA(sk)
            for mn, M in ms.items():
                K = SHA(b'DIAL4-ENVELOPE\x00' + M + trace[32:64] + FW_SHA + SHA(trace))
                for an, aad in aads.items():
                    try:
                        pt = aesgcm.gcm_decrypt(K, nonce, aad, ct + tag)
                    except Exception:
                        continue
                    if pt and (pt[:1] == b'{' or b'ISCTF' in pt):
                        hits += 1
                        print('!!! HIT entry%d %s AAD=%s M=%s' % (ei, vname, an, mn))
                        print(pt.decode('utf-8', 'replace'))
    print('hits', hits)


if __name__ == '__main__':
    main()
