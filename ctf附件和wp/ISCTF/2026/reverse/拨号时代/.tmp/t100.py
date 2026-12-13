"""t100: focused sweep with multiple hex6 variants and structural field candidates."""
import sys, struct, hashlib, zipfile, json, base64, itertools, time
sys.path.insert(0, '.')
import t23, t65
from aesgcm import AES
from gatetest import gate

apk = zipfile.ZipFile('../拨号时代.apk')
arch = apk.read('assets/backup_session.bin'); diag = apk.read('assets/diagnostic_trace.bin')
fw = apk.read('assets/dsp_handler.bin')
zp = zipfile.ZipFile('apk/assets/pool.snapshot')
sesskey = bytes.fromhex(zp.read('session.key').strip().decode())
der = open('priv.der', 'rb').read()
sha = lambda *a: hashlib.sha256(b''.join(a)).digest()

n = struct.unpack_from('<I', arch, 8)[0]; off = 12; RECS = []
for _ in range(n):
    cid = arch[off:off+16]; hint = arch[off+16:off+32]
    tl, sl = struct.unpack_from('<II', arch, off+32)
    tr = arch[off+40:off+40+tl]; se = arch[off+40+tl:off+40+tl+sl]
    off += 40 + tl + sl; RECS.append((cid, hint, tr, se))
cid, hint, tr, se = RECS[0]
pe = struct.unpack_from('<I', se, 96)[0]
obsoff = struct.unpack_from('<I', tr, 28)[0]
OBS = [struct.unpack_from('<IIIH', tr, obsoff + 16*i) for i in range(20)]
DOBS = [struct.unpack_from('<IIII', diag, 16 + 16*i) for i in range(4)]
ret, out40, _ = t23.run(se, hint, pe)
M = out40[:32]
trnonce = tr[32:64]; sessnonce = se[16:48]; trdig = se[48:80]
sha_diag = sha(diag); sha_der = sha(der); fwsha = sha(fw); trsha = sha(tr)
K_outer = sha(b'DIAL4-ENVELOPE', b'\x00', M, trnonce, fwsha, trsha)
SRAM = bytes.fromhex('df8af3f9a2c9d050f667776cd76654a6192d4210ccfe8484b6fa916d00651a492663e7aa4a0ee1df734ef68120ee1b21')
STATE20 = bytes.fromhex('bab05d89e4bbc18ca204bd616724f8ef')

env = json.loads('{"session_id":"95a6d606576a711b476000b3024488aa","operation":180,"sequence":114}')
envfull = json.loads(open('env_json.txt').read()) if False else None

def sink_seq(init, seq_items, swap=False):
    sk = t65.Sink(init)
    outs = []
    for it in seq_items:
        rnd, stim = it[0], it[1]
        inp = struct.pack('<II', stim, rnd) if swap else struct.pack('<II', rnd, stim)
        r, o = sk.call(inp)
        outs.append(o)
    return sk.state(), outs

obs_round = sorted(OBS, key=lambda o: o[0])
obs_phys = list(OBS)
H6V = {}
for nm, seq, swap in [('cont', obs_round, False), ('fresh', [], False),
                      ('cont_physdiag', obs_round, False)]:
    st, outs = sink_seq(hint, seq + ([], [])[0] if False else seq, swap)
    dseq = sorted(DOBS, key=lambda d: d[0]) if nm != 'cont_physdiag' else list(DOBS)
    st2, douts = sink_seq_from(st, dseq)
    H6V[nm] = b''.join(douts)
