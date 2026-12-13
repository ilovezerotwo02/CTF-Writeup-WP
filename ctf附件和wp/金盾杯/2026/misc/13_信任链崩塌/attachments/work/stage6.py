import json, hashlib
from Crypto.Cipher import AES

D = r'D:\桌面\信任链崩塌'
case = json.load(open(D + r'\src\attachments\case.json', encoding='utf-8'))
rsa = json.load(open(D+r'\work\rsa.json'))
fault = json.load(open(D+r'\work\fault.json'))
d = int(json.load(open(D+r'\work\d.json'))['d'], 16)

K1 = bytes.fromhex(rsa['m'].replace('0x','').zfill(64))
cands = {
 'K1': K1,
 'sha256K1': hashlib.sha256(K1).digest(),
 'd': d.to_bytes(32,'big'),
 'faultkey': bytes.fromhex(fault['key']),
 'sha256fault': hashlib.sha256(bytes.fromhex(fault['key'])).digest(),
}
for name, blob in (('sealed', case['sealed_payload']), ('boot', case['boot_capsule'])):
    ct = bytes.fromhex(blob['ciphertext_and_tag'])
    nonce = bytes.fromhex(blob['nonce'])
    aad = blob['aad'].encode()
    for kn, key in cands.items():
        c = AES.new(key, AES.MODE_GCM, nonce=nonce); c.update(aad)
        try:
            pt = c.decrypt_and_verify(ct[:-16], ct[-16:])
            print(f'*** {name} with {kn}: {pt}')
            open(D+f'\\work\\{name}.bin','wb').write(pt)
        except Exception:
            pass
print('done')
