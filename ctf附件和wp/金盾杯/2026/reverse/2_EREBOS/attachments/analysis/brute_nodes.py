import re,subprocess,concurrent.futures,os
from pathlib import Path
root=Path(r'D:\桌面\EREBOS\__triage_extract__\src\erebos')
d=(root/'loom').read_bytes()
c=[x.decode() for x in re.findall(rb'AttestationGuardNode_[0-9]+_([0-9a-f]{64})',d)]
print('candidates',len(c),flush=True)
def test(item):
 i,h=item
 try:
  p=subprocess.run([str(root/'loom'),h],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=10)
  out=p.stdout.decode(errors='replace')
  if 'remains silent' not in out: return i,h,out
 except Exception as e: return i,h,'ERR '+repr(e)
 return None
with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
 for r in ex.map(test,enumerate(c)):
  if r: print('HIT',r,flush=True)
print('done',flush=True)
