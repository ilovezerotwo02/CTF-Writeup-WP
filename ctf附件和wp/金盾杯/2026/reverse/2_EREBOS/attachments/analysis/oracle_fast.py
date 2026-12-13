import sys,subprocess,concurrent.futures,time
from pathlib import Path
root=Path(r'D:\桌面\jdxab\reverse\2_EREBOS\attachments\__triage_extract__\src\erebos')
b=bytearray((root/'loom').read_bytes())
b[0x14cb:0x14d1]=b'\x90'*6
b[0x14ed:0x14fa]=bytes.fromhex('488dbc2460000000e932000000')
p=root/'loom_oracle';p.write_bytes(b);p.chmod(0o755)
target=(root/'target.bin').read_bytes()
def oracle(t):
 r=subprocess.run(['./loom_oracle',t.hex()],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=10)
 return r.stdout.split(b'\n',1)[1][:-1]
if __name__=='__main__':
 print('zero',oracle(bytes(32)).hex(),flush=True)
 for last in range(256):
  out=oracle(bytes(31)+bytes([last]))
  if out==target: print('LAST',last,flush=True)
 print('done',flush=True)
