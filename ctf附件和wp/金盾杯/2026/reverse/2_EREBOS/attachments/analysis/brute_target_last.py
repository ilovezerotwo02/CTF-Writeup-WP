from pathlib import Path
import subprocess
root=Path(r'D:\桌面\jdxab\reverse\2_EREBOS\attachments\__triage_extract__\src\erebos')
t=(root/'target.bin').read_bytes()
for i in range(256):
 x=t[:31]+bytes([i])
 r=subprocess.run(['./loom',x.hex()],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 out=r.stdout.decode(errors='replace')
 if 'remains silent' not in out:
  print('FOUND',x.hex(),r.returncode,repr(out))
print('done')
