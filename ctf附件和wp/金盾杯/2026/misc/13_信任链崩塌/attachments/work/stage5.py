import json
from Crypto.Cipher import AES

D = r'D:\桌面\信任链崩塌'
case = json.load(open(D + r'\src\attachments\case.json', encoding='utf-8'))
rsa = json.load(open(D + r'\work\rsa.json'))
key = bytes.fromhex(rsa['m'].replace('0x','').zfill(64))
print('key len', len(key), key.hex())

sp = case['sealed_payload']
ct = bytes.fromhex(sp['ciphertext_and_tag'])
nonce = bytes.fromhex(sp['nonce'])
aad = sp['aad'].encode()
c = AES.new(key, AES.MODE_GCM, nonce=nonce)
c.update(aad)
try:
    pt = c.decrypt_and_verify(ct[:-16], ct[-16:])
    print('OK ->', pt)
    open(D+r'\work\sealed.bin','wb').write(pt)
except Exception as ex:
    print('fail', type(ex).__name__, ex)
    # try raw decrypt
    c2 = AES.new(key, AES.MODE_GCM, nonce=nonce); c2.update(aad)
    print('raw:', c2.decrypt(ct))
