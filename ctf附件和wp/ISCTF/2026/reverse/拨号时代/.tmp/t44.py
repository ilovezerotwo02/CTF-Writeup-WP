import hashlib
import io
import struct
import zipfile

apk = zipfile.ZipFile('../拨号时代.apk')
pcap = open('payload.bin', 'rb').read()
tail = pcap[-32:]
print('pcap tail   ', tail.hex())

names = [n for n in apk.namelist() if not n.endswith('/')]
cands = {}
for n in names:
    d = apk.read(n)
    cands['sha256(' + n + ')'] = hashlib.sha256(d).digest()
    cands['sha256(sha256(' + n + '))'] = hashlib.sha256(hashlib.sha256(d).digest()).digest()
    if n.endswith('.bin'):
        cands['raw32@0(' + n + ')'] = d[:32]
        cands['raw32@end(' + n + ')'] = d[-32:]

snap = apk.read('assets/pool.snapshot')
zs = zipfile.ZipFile(io.BytesIO(snap))
for n in zs.namelist():
    d = zs.read(n)
    cands['sha256(snap/' + n + ')'] = hashlib.sha256(d).digest()
    cands['raw32(snap/' + n + ')'] = d[:32]
    cands['rawend32(snap/' + n + ')'] = d[-32:]
    if n == 'session.key':
        cands['session.key hex'] = bytes.fromhex(d.decode().strip())

# pcap derived
cands['sha256(payload)'] = hashlib.sha256(pcap).digest()
cands['sha256(der)'] = hashlib.sha256(pcap[8 + 4:8 + 4 + 1218]).digest()
cands['sha256(pcap head)'] = hashlib.sha256(pcap[:8]).digest()
cands['sha256(pcap[:-32])'] = hashlib.sha256(pcap[:-32]).digest()

for k, v in cands.items():
    if v == tail:
        print('TAIL MATCH:', k)
    elif v[:16] == tail[:16]:
        print('TAIL half match:', k)
print('--- 8/16 byte candidate lengths ---')
for k, v in cands.items():
    if len(v) in (8, 16):
        print(k, v.hex())
