"""扩大固件/材料候选：libdial、classes.dex、整包 APK 等。"""
import hashlib
import struct
import sys

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')
import aesgcm

X4 = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044'
                   'c700000072000000')
A = r'.tmp\apk'
d = open(A + r'\assets\backup_session.bin', 'rb').read()
n = struct.unpack_from('<I', d, 8)[0]
es, off = [], 12
for _ in range(n):
    tl, sl = struct.unpack_from('<2I', d, off + 32)
    es.append((d[off:off + 16], d[off + 16:off + 32],
               d[off + 40:off + 40 + tl],
               d[off + 40 + tl:off + 40 + tl + sl]))
    off += 40 + tl + sl

sha = lambda b: hashlib.sha256(b).digest()


def fw_cands():
    out = {}
    for nm, path in (('dsp', r'\assets\dsp_handler.bin'),
                     ('diag', r'\assets\diagnostic_trace.bin'),
                     ('libdial', r'\lib\arm64-v8a\libdial.so'),
                     ('dex', r'\classes.dex')):
        try:
            out[nm] = sha(open(A + path, 'rb').read())
        except OSError:
            pass
    try:
        out['apk'] = sha(open(r'.tmp\apk.zip', 'rb').read())
    except OSError:
        pass
    return out


def main():
    fws = fw_cands()
    print('fw candidates:', {k: v.hex()[:16] for k, v in fws.items()})
    cap, hint, tr, se = es[0]
    i = se.find(b'ENV4')
    tail = se[i:]
    nonce = tail[4:16]
    ln = struct.unpack_from('<H', tail, 16)[0]
    tag = tail[18:34]
    ct = tail[34:34 + ln]
    sess = se[:i]
    tr_sha = sha(tr)
    sess_sha = sha(sess)

    Ms = {}
    for a in range(0, 9):
        for L in (16, 24, 32, 40):
            if a + L <= 40:
                Ms['x4[%d:%d]' % (a, a + L)] = X4[a:a + L]
    # 也把 op/seq 拼在前面
    Ms['opseq+x4[:24]'] = X4[32:40] + X4[:24]
    Ms['x4[:24]+opseq'] = X4[:24] + X4[32:40]
    Ms['sha_x4'] = sha(X4)
    Ms['sha_x4[:32]'] = sha(X4[:32])

    aads = {
        'sha_se+tr+env18': sess_sha + tr_sha + tail[:18],
        'sha(se+tr+env18)': sha(sess + tr + tail[:18]),
        'sha(se)+tr+env18': sess_sha + tr_sha + tail[:18],
    }
    nonces = {'trn': tr[32:64], 'se16': se[16:48]}

    hits = 0
    for mn_, M in Ms.items():
        for fn, fs in fws.items():
            for nn, tn in nonces.items():
                K = sha(b'DIAL4-ENVELOPE\x00' + M + tn + fs + tr_sha)
                for an, ad in aads.items():
                    try:
                        pt = aesgcm.gcm_decrypt(K, nonce, ad, ct + tag)
                    except Exception:
                        continue
                    if pt:
                        print('*** HIT M=%s fw=%s n=%s aad=%s' % (mn_, fn, nn, an))
                        print('    pt =', pt)
                        hits += 1
    print('hits =', hits)


if __name__ == '__main__':
    main()
