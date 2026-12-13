import hashlib
import struct

import aesgcm
import t20
import t23

fw = open('apk/assets/dsp_handler.bin', 'rb').read()
FWSHA = hashlib.sha256(fw).digest()
MAGIC = b'DIAL4-ENVELOPE'


def parse_env(se, pe):
    t = se[pe:]
    assert t[:4] == b'ENV4', t[:8]
    nonce = t[4:16]
    clen = struct.unpack('<H', t[16:18])[0]
    tag = t[18:34]
    ct = t[34:34 + clen]
    return nonce, clen, tag, ct, t[:18]


def derive(M, trnonce, trsha, se, pe):
    k = hashlib.sha256(MAGIC + b'\x00' + M + trnonce + FWSHA + trsha).digest()
    aad = hashlib.sha256(se[:pe]).digest() + trsha + parse_env(se, pe)[4]
    return k, aad


for i, (cid, hint, tr, se) in enumerate(t20.RECS):
    pe = struct.unpack('<I', se[96:100])[0]
    ret, out40, _ = t23.run(se, hint, pe)
    print('==== rec%d ret=%s' % (i, 'OK' if ret == 0x28 else hex(ret)))
    print('   out40 =', out40.hex())
    if ret != 0x28:
        continue
    trsha = hashlib.sha256(tr).digest()
    trnonce = tr[32:64]
    envnonce, clen, tag, ct, hdr18 = parse_env(se, pe)
    print('   env: nonce=%s clen=%d tag=%s ctlen=%d' % (envnonce.hex(), clen, tag.hex(), len(ct)))
    cands = {'first32': out40[:32], 'last32': out40[8:40], 'all40sha': hashlib.sha256(out40).digest()}
    for name, M in cands.items():
        k, aad = derive(M, trnonce, trsha, se, pe)
        pt = aesgcm.gcm_decrypt(k, envnonce, ct, tag, aad)
        print('   M=%-8s %s' % (name, 'DECRYPT OK: ' + pt.decode('utf-8', 'replace') if pt else 'tag fail'))
