import struct
import subprocess
import os

SC = open('shellcode.bin', 'rb').read()
print('len', len(SC))

BASE = 0x10000
CODE_OFF = 0x1000
# ELF64 header
ehdr = bytearray(64)
ehdr[0:4] = b'\x7fELF'
ehdr[4] = 2      # 64-bit
ehdr[5] = 1      # little
ehdr[6] = 1      # version
ehdr[16:18] = struct.pack('<H', 2)      # ET_EXEC
ehdr[18:20] = struct.pack('<H', 183)    # EM_AARCH64
ehdr[20:24] = struct.pack('<I', 1)
ehdr[24:32] = struct.pack('<Q', BASE + CODE_OFF)  # entry
ehdr[32:40] = struct.pack('<Q', 64)     # phoff
ehdr[52:54] = struct.pack('<H', 64)
ehdr[54:56] = struct.pack('<H', 56)
ehdr[56:58] = struct.pack('<H', 1)
if False:
    pass

phdr = bytearray(56)
phdr[0:4] = struct.pack('<I', 1)             # PT_LOAD
phdr[4:8] = struct.pack('<I', 5)             # RX
phdr[8:16] = struct.pack('<Q', CODE_OFF)     # offset
phdr[16:24] = struct.pack('<Q', BASE + CODE_OFF)
phdr[24:32] = struct.pack('<Q', BASE + CODE_OFF)
phdr[32:40] = struct.pack('<Q', len(SC))
phdr[40:48] = struct.pack('<Q', len(SC))
phdr[48:56] = struct.pack('<Q', 0x1000)

out = bytearray(ehdr) + bytearray(phdr)
out += b'\x00' * (CODE_OFF - len(out))
out += SC
open('sc.elf', 'wb').write(bytes(out))

OD = r'C:\Users\ASUS\Tools\llvm-mingw-20260908-ucrt-x86_64\bin\llvm-objdump.exe'
r = subprocess.run([OD, '-d', '--no-show-raw-insn', '--triple=aarch64', 'sc.elf'],
                   capture_output=True, text=True)
txt = r.stdout
open('sc.asm', 'w', encoding='utf-8').write(txt)
print(txt[:3000])
print('ERR', r.stderr[:500])
