"""广域搜索：M 各种切法 × 多种固件摘要 × 多种 nonce × 多种 AAD。"""
import hashlib
import struct
import sys

sys.path.insert(0, '.tmp')
sys.stdout.reconfigure(encoding='utf-8')
import aesgcm

X4 = bytes.fromhex('df042b862802d45956ac43941f5ed211cb503b3b382551a0003fdc3bbdd55044'
                   'c700000072000000')
ASSETS = r'.tmp\apk\assets'
d = open(ASSETS + r'\backup_session.bin', 'rb').read()
n = struct.unpack_from('<I', d, 8)[0]
es, off = [], 12
for _ in range(n):
    tl, sl = struct.unpack_from('<2I', d, off + 32)
    es.append((d[off:off + 16], d[off + 16:off + 32],
               d[off + 40:off + 40 + tl],
               d[off + 40 + tl:off + 40 + tl + sl]))
    off += 40 + tl + sl

sha = lambda b: hashlib.sha256(b).digest()
FW = open(ASSETS + r'\dsp_handler.bin', 'rb').read()
DT = open(ASSETS + r'\diagnostic_trace.bin', 'rb').read()


def main():
    fws = {
        'dsp': sha(FW),
        'diag': sha(DT),
        'first0x484': sha(FW[:0x484]),
        'seg1': sha(FW[0x484:]),
        'rodata': sha(FW[0:0x484]),
    }
    Ms = {}
    for a in range(0, 9):
        for L in (16, 32):
            if a + L <= 40:
                Ms['x4[%d:%d]' % (a, a + L)] = X4[a:a + L]
    Ms['x4all40'] = X4
    Ms['sha_x4'] = sha(X4)
    Ms['x4[:32]+x4[:8]'] = X4[:32] + X4[:8]

    for ri, (cap, hint, tr, se) in enumerate(es):
        i = se.find(b'ENV4')
        tail = se[i:]
        nonce = tail[4:16]
        ln = struct.unpack_from('<H', tail, 16)[0]
        tag = tail[18:34]
        ct = tail[34:34 + ln]
        sess = se[:i]
        tr_sha = sha(tr)
        sess_sha = sha(sess)
        nonces = {
            'tr[32:64]': tr[32:64],
            'tr[:32]': tr[:32],
            'se[16:48]': se[16:48],
            'tr[64:96]': tr[64:96],
        }
        aads = {
            'sha_se+tr+env18': sess_sha + tr_sha + tail[:18],
            'sha(se+tr+env18)': sha(sess + tr + tail[:18]),
            'sha_se+tr+se18': sess_sha + tr_sha + se[:18],
            'sha_se+tr': sess_sha + tr_sha,
            'sha_se+tr+nonce': sess_sha + tr_sha + nonce,
            'sha(se)+sha(tr)+sha(env18)': sess_sha + tr_sha + sha(tail[:18]),
        }
        hits = 0
        for mn_, M in Ms.items():
            for fn, fs in fws.items():
                for nn, tn in nonces.items():
                    for ksep in (b'DIAL4-ENVELOPE\x00', b'DIAL4-ENVELOPE'):
                        K = sha(ksep + M + tn + fs + tr_sha)
                        for an, ad in aads.items():
                            try:
                                pt = aesgcm.gcm_decrypt(K, nonce, ad, ct + tag)
                            except Exception:
                                continue
                            if pt:
                                print('*** rec%d HIT M=%s fw=%s n=%s aad=%s' %
                                      (ri, mn_, fn, nn, an))
                                print('    pt =', pt)
                                hits += 1
        print('rec%d hits=%d (len=%d nonce=%s)' % (ri, hits, ln, nonce.hex()))
        if ri == 0:
            break


if __name__ == '__main__':
    main()
