"""M 已到手（rec0 的 x4[:32]），穷举 AAD / K 变体解 ENV4。"""
import hashlib
import itertools
import struct
import sys

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')
import aesgcm

X4 = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044'
                   'c700000072000000')

d = open(r'.tmp\apk\assets\backup_session.bin', 'rb').read()
n = struct.unpack_from('<I', d, 8)[0]
es, off = [], 12
for _ in range(n):
    cap = d[off:off + 16]
    hint = d[off + 16:off + 32]
    tl, sl = struct.unpack_from('<2I', d, off + 32)
    tr = d[off + 40:off + 40 + tl]
    se = d[off + 40 + tl:off + 40 + tl + sl]
    es.append((cap, hint, tr, se))
    off += 40 + tl + sl

fw_sha = hashlib.sha256(open(r'.tmp\apk\assets\dsp_handler.bin', 'rb').read()).digest()
dt_sha = hashlib.sha256(open(r'.tmp\apk\assets\diagnostic_trace.bin', 'rb').read()).digest()
sha = lambda b: hashlib.sha256(b).digest()


def main():
    cap, hint, tr, se = es[0]
    i = se.find(b'ENV4')
    tail = se[i:]
    nonce = tail[4:16]
    ln = struct.unpack_from('<H', tail, 16)[0]
    tag = tail[18:34]
    ct = tail[34:34 + ln]
    sess = se[:i]
    envhdr = tail[:18]
    tr_sha = sha(tr)
    sess_sha = sha(sess)
    trn = tr[32:64]

    Ms = {
        'x4[:32]': X4[:32],
        'x4[8:40]': X4[8:40],
        'x4[:16]*2': X4[:16] * 2,
        'x4[:32]rev': X4[:32][::-1],
    }
    keyseps = [b'DIAL4-ENVELOPE\x00', b'DIAL4-ENVELOPE',
               b'DIAL4-ENVELOPE\x00\x00', b'BS2-SEAL\x00', b'']
    nonces = {'trn': trn, 'sen': se[16:48], 'trn2': trn[::-1]}
    fws = {'fsha': fw_sha, 'dsha': dt_sha}
    aads = {}
    aads['sha_se+sha_tr+env18'] = sess_sha + tr_sha + envhdr
    aads['sha(that)'] = sha(sess_sha + tr_sha + envhdr)
    aads['sha_se+sha_tr+sess18'] = sess_sha + tr_sha + se[:18]
    aads['sha(sha_se+sha_tr+sess18)'] = sha(sess_sha + tr_sha + se[:18])
    aads['env18+sha_se+sha_tr'] = envhdr + sess_sha + tr_sha
    aads['raw_sess+tr+env18'] = sess + tr + envhdr
    aads['sha(raw)'] = sha(sess + tr + envhdr)
    aads['sha_tr+sha_se+env18'] = tr_sha + sess_sha + envhdr

    hits = 0
    for mn_, M in Ms.items():
        for ks in keyseps:
            for nn, tn in nonces.items():
                for fn, fs in fws.items():
                    K = sha(ks + M + tn + fs + tr_sha)
                    for an, ad in aads.items():
                        try:
                            pt = aesgcm.gcm_decrypt(K, nonce, ad, ct + tag)
                        except Exception:
                            continue
                        if pt:
                            print('*** HIT M=%s k=%r n=%s fw=%s aad=%s' % (mn_, ks, nn, fn, an))
                            print('    pt =', pt)
                            hits += 1
    print('hits =', hits)


if __name__ == '__main__':
    main()
