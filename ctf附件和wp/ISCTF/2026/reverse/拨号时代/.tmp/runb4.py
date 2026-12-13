"""跑 dsp_handler.bin 的 0xb4 主会话处理器：x1=16B 状态, x2=session, x4=输出 40B。"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import arm64
import cal93

M = 0xFFFFFFFF


def make_prog():
    import subprocess
    OBJDUMP = r'C:\Users\ASUS\Tools\llvm-mingw-20260908-ucrt-x86_64\bin\llvm-objdump.exe'
    p = subprocess.run([OBJDUMP, '-d', '--no-show-raw-insn',
                        '--start-address=0x1010484', '--stop-address=0x1011a0c',
                        cal93.FW], capture_output=True, text=True, errors='replace')
    return arm64.parse(p.stdout, 0x1010484, 0x1011a0c), p.stdout


def run_b4(key16, session, trace=False, maxsteps=4_000_000):
    prog, dis = make_prog()
    mem = arm64.Mem()
    mem.add(0x1000000, 0x1000)[0:len(cal93.SEG0)] = cal93.SEG0
    mem.add(0x1010484, 0x2000)[0:len(cal93.SEG1)] = cal93.SEG1
    mem.add(0x70000000, 0x80000)      # 大栈
    kb = mem.add(0x30000000, 0x100)
    kb[0:16] = key16
    sb = mem.add(0x30100000, 0x2000)
    sb[0:len(session)] = session
    ob = mem.add(0x30200000, 0x200)

    cpu = arm64.CPU(mem, prog, 0x1010484)
    cpu.SP = 0x70070000
    cpu.set('x0', 0xB4)
    cpu.set('x1', 0x30000000)
    cpu.set('x2', 0x30100000)
    cpu.set('x3', len(session))
    cpu.set('x4', 0x30200000)
    cpu.ret_sentinel = 0xDEAD0000
    cpu.run(maxsteps=maxsteps)
    return cpu.get('w0'), bytes(ob[:0x40]), bytes(ob[:0x100]), dis


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    tr, se = cal93.load_rec(0)
    endoff = struct.unpack_from('<I', se, 96)[0]
    sess = se[:endoff]
    print('session len', len(sess), 'magic', sess[:8])
    for key in (bytes(16), bytes(range(16)), tr[32:48]):
        try:
            w0, out, _, _ = run_b4(key, sess)
            print('key=%s -> w0=%#x out=%s' % (key.hex(), w0, out.hex()))
        except Exception as e:
            print('key=%s -> EXC %s: %s' % (key.hex(), type(e).__name__, e))
