from pathlib import Path
import subprocess,concurrent.futures
root=Path(r'D:\桌面\jdxab\reverse\2_EREBOS\attachments\__triage_extract__\src\erebos')
t=(root/'target.bin').read_bytes()
def test(i):
 x=t[:31]+bytes([i])
 r=subprocess.run(['./loom',x.hex()],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 out=r.stdout.decode(errors='replace')
 return i,x.hex(),r.returncode,out
with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
 for i,h,rc,out in ex.map(test,range(256)):
  if 'remains silent' not in out: print('FOUND',i,h,rc,repr(out),flush=True)
print('done',flush=True)
