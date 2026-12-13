import re,subprocess,concurrent.futures
from pathlib import Path
root=Path(r'D:\桌面\EREBOS\__triage_extract__\src\erebos')
b=bytearray((root/'loom').read_bytes())
b[0x14cb:0x14d1]=b'\x90'*6
b[0x14ed:0x14fa]=bytes.fromhex('488dbc2480000000')+bytes.fromhex('e932000000')
p=root/'loom_oracle';p.write_bytes(b);p.chmod(0o755)
d=(root/'loom').read_bytes()
vals=[m.group(1).decode() for m in re.finditer(rb'AttestationGuardNode_[0-9]+_([0-9a-f]+)',d)]
cands=[v.zfill(64) for v in vals if len(v)<=64]
print('cands',len(cands),flush=True)
def test(item):
 i,h=item
 try:
  r=subprocess.run(['./loom_oracle',h],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=10)
  out=r.stdout.split(b'\n',1)[1][:-1]
  return i,h,out.hex()
 except Exception as e:return i,h,'ERR '+repr(e)
with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
 for r in ex.map(test,enumerate(cands)):
  if r[2]==(root/'target.bin').read_bytes().hex():print('HIT',r,flush=True)
print('done',flush=True)
