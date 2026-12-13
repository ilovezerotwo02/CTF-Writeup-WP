import subprocess
import sys

OBJDUMP = r'C:\Users\ASUS\Tools\llvm-mingw-20260908-ucrt-x86_64\bin\llvm-objdump.exe'
so = 'apk/lib/arm64-v8a/libdial.so'

lo = sys.argv[1] if len(sys.argv) > 1 else '0x149b8'
hi = sys.argv[2] if len(sys.argv) > 2 else '0x15300'
n = int(sys.argv[3]) if len(sys.argv) > 3 else 100000

r = subprocess.run([OBJDUMP, '-d', '--no-show-raw-insn', '--triple=aarch64',
                    '--start-address=' + lo, '--stop-address=' + hi, so],
                   capture_output=True, text=True)
print(r.stdout)
if r.returncode:
    print('RC', r.returncode, r.stderr[:2000])
