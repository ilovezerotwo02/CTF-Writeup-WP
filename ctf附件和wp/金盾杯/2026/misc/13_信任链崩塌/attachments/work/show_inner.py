import json, hashlib, math
from Crypto.Cipher import AES

D = r'D:\桌面\信任链崩塌'
case = json.load(open(D + r'\src\attachments\case.json', encoding='utf-8'))
fault = json.load(open(D + r'\work\fault.json'))
pt = bytes.fromhex(fault['pt'])
print(len(pt))
print(pt.decode())
inner = json.loads(pt)
json.dump(inner, open(D+r'\work\inner.json','w'), indent=1)
