import struct
import subprocess

OBJDUMP = r'C:\Users\ASUS\Tools\llvm-mingw-20260908-ucrt-x86_64\bin\llvm-objdump.exe'
FW = 'apk/assets/dsp_handler.bin'
fw = open(FW, 'rb').read()

# code segment: file [0x484, 0x200c) -> vaddr 0x1010484
for va in (0x1010ac0, 0x1010ac4, 0x1010abc, 0x1010b74, 0x1010b6c):
    off = 0x484 + (va - 0x1010484)
    w = struct.unpack('<I', fw[off:off + 4])[0]
    print('%08x bytes=%s insn=%08x' % (va, fw[off:off + 4].hex(), w))
    if (w & 0xFF000010) == 0x54000000:
        cond = w & 0xF
        imm19 = (w >> 5) & 0x7FFFF
        if imm19 & 0x40000:
            imm19 -= 0x80000
        names = ['eq', 'ne', 'hs', 'lo', 'mi', 'pl', 'vs', 'vc',
                 'hi', 'ls', 'ge', 'lt', 'gt', 'le', 'al', 'nv']
        print('   B.cond cond=%d (%s) target=%#x' % (cond, names[cond], va + imm19 * 4))
    if (w & 0x7F000000) == 0x31000000:
        print('   -> CMP/CMN(imm) sf=%d op=%d' % ((w >> 31) & 1, (w >> 30) & 1))

out = subprocess.run([OBJDUMP, '-d', '--triple=aarch64', '--start-address=0x1010ab0',
                      '--stop-address=0x1010ad0', FW], capture_output=True)
print(out.stdout.decode('utf-8', 'replace'))
print(out.stderr.decode('utf-8', 'replace'))
