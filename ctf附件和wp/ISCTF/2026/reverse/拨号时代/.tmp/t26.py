import hashlib
import struct

import aesgcm
import t20
import t23

FWSHA = hashlib.sha256(open('apk/assets/dsp_handler.bin', 'rb').read()).digest()


def parse_env(se, pe):
    t = se[pe:]
    assert t[:4] == b'ENV4'
    nonce = t[4:16]
    clen = struct.unpack('<H', t[16:18])[0]
    tag = t[18:34]
    ct = t[34:34 + clen]
    return nonce, clen, tag, ct, t[:18]


for si, (cid, hint, tr, se) in enumerate(t20.RECS):
    pe = struct.unpack('<I', se[96:100])[0]
    for hi, (_, h2, _, _) in enumerate(t20.RECS):
        ret, out40, _ = t23.run(se, h2, pe)
        if ret != 0x28:
            continue
        M = out40[:32]
        trsha = hashlib.sha256(tr).digest()
        trnonce = tr[32:64]
        k = hashlib.sha256(b'DIAL4-ENVELOPE' + b'\x00' + M + trnonce + FWSHA + trsha).digest()
        en, clen, tag, ct, hdr18 = parse_env(se, pe)
        aad = hashlib.sha256(se[:pe]).digest() + trsha + hdr18
        pt = aesgcm.gcm_decrypt(k, en, ct, tag, aad)
        print('sess%d hint%d ret=OK  %s' % (si, hi, 'DECRYPT OK' if pt else 'tag fail'))
        if pt:
            print('   ', pt.decode('utf-8', 'replace'))
