import subprocess,concurrent.futures,os
from pathlib import Path
root=Path(r'D:\桌面\EREBOS\__triage_extract__\src\erebos')
b=bytearray((root/'loom').read_bytes())
# Force first compare success; at second failure print SPN output at rsp+0x80.
b[0x14cb:0x14d1]=b'\x90'*6
b[0x14ed:0x14fa]=bytes.fromhex('488dbc2480000000')+bytes.fromhex('e932000000')
p=root/'loom_oracle'; p.write_bytes(b); p.chmod(0o755)
target=(root/'target.bin').read_bytes()
def oracle(t):
 r=subprocess.run(['./loom_oracle',t.hex()],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=10)
 # banner ends with newline; puts adds one newline to 32-byte output
 return r.stdout.split(b'\n',1)[1][:-1]
if __name__=='__main__':
 for last in range(256):
  out=oracle(bytes(31)+bytes([last]))
  if out==target: print('LAST',last,flush=True)
 print('last done',flush=True)
