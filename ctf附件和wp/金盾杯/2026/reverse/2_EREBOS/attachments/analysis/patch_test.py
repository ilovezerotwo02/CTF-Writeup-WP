import ctypes,subprocess,tempfile,os
from pathlib import Path
root=Path(r'D:\桌面\EREBOS\__triage_extract__\src\erebos')
src=(root/'loom').read_bytes()
b=bytearray(src)
# main: call 0x404790 at 0x4014c4 -> NOP; force first compare success
b[0x14c4:0x4014c4+5]=b'\x90'*5
# second call at 0x4014e6 -> NOP; force second compare success
b[0x14e6:0x4014e6+5]=b'\x90'*5
p=root/'loom_patched_test'
p.write_bytes(b); p.chmod(0o755)
r=subprocess.run(['./loom_patched_test','0'*64],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
print('rc',r.returncode)
print('stdout',r.stdout)
print('stderr',r.stderr)
