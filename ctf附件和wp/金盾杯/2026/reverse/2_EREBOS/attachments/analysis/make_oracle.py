from pathlib import Path
import struct
root=Path(r'D:\桌面\jdxab\reverse\2_EREBOS\attachments\__triage_extract__\src\erebos')
b=bytearray((root/'loom').read_bytes())
assert len(b)==1200039
cave=0x404800; off=0x4800
code=bytes.fromhex('488db42460000000') # lea rsi,[rsp+0x60]
code+=bytes.fromhex('ba20000000')     # mov edx,32
code+=bytes.fromhex('bf01000000')     # mov edi,1
code+=bytes.fromhex('b801000000')     # mov eax,1 (write)
code+=bytes.fromhex('0f05')
code+=bytes.fromhex('bf3c000000')     # exit(0)
code+=bytes.fromhex('31f6b83c0000000f05')
assert off+len(code)<len(b)
b[off:off+len(code)]=code
src=0x14b5
b[src:src+5]=b'\xe9'+struct.pack('<i',cave-(0x4014b5+5))
assert len(b)==1200039
p=root/'loom_oracle';p.write_bytes(b);p.chmod(0o755)
print('oracle',p,len(b),'code',code.hex())
