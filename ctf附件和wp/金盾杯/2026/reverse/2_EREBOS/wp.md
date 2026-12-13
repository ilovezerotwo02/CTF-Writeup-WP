# EREBOS（第2题 Reverse）

附件解开后是五个文件。loom 是去掉符号的 Linux x86-64 程序，target.bin 是三十二字节的变换目标，vault.bin 存加密记录、头是 LOOMBOX1，README 说明输入格式，还有一个 SHA256SUMS 校验表。

四个文件的哈希全部通过。README 要求输入六十四个十六进制字符，也就是三十二字节的票据。

target.bin 的内容是 a2eed887 开头的那串。

第一件事是识别干扰。loom 的尾部混了一大段文字，讲 enclave、外部密钥、工具错误之类。看 ELF 的加载段就知道，这些文字落在所有 PT_LOAD 段的文件范围之外，根本不参与执行。如果顺着这些字符串去猜逻辑，会走进死胡同。判据很简单，比较 p_offset 加 p_filesz 和文件总长，后者更大就说明有段外数据。

主函数从 0x4010e0 开始，处理完十六进制输入之后有两个关键调用。0x402e80 根据票据生成一份上下文，存在 0x4080c0。0x403ca0 用这份上下文变换三十二字节，输出校验值，同时把每一步的中间状态写进一块 0x440 字节的轨迹缓冲区。

轨迹缓冲区0x440 正好是三十四个三十二字节，也就是十八次仿射加十六次替换的全部中间态。顺序是 A0、A1、S0、A2、S1 一直到 A16、S15、A17。

还有一点，上下文是根据票据动态生成的，不是静态数据。换个票据表就变了，所以不能直接从 ELF 里把表抠出来用。要分析必须先跑一次生成函数拿上下文，而且分析用的上下文只对那一个票据有效。我的做法是用全零票据生成一份，然后用同一份跑变换，这样看到的表和程序用的是同一份。

上下文的布局是这样的。偏移零是六十四 K 的 GF(2^8) 乘法表，0x10000 起是仿射层矩阵，十八组每组三十二乘三十二，0x14800 起是仿射层常量，0x94c40 是行置换，0x94e80 是列置换，0x950c0 和 0x952c0 是替换层的两个参数，0x954c0 是替换层的 bank 选择，0x95550 是输出字节编码表。整块一共 0x108090 字节，约一兆。

仿射层的正向是三步。先按行置换和列置换取值，得到一个三十二乘三十二的矩阵和一组常量；再做 GF(2^8) 上的矩阵乘加常量异或；最后每个字节过自己的输出编码表。

逆向就反过来。先用逆表把输出编码表撤掉、减掉常量，得到右端项；再在 GF(2^8) 上做高斯消元求矩阵方程。这里的主元消去要用有限域的乘法和求逆，不是普通乘除。二十八次仿射各一张矩阵，每张单独求逆。

替换层会调整位置。每个位置有三个参数，来源下标、乘数、加数，正向是取出源位置的字节、乘加之后过表。源下标不是当前位置，这一层会做字节换位，输出的第 i 个字节取自输入的第 src 个字节。

逆向的时候，先把每个位置的完整映射表建出来，也就是对 0 到 255 逐个算一遍，确认它确实是置换，再建逆表，然后写回源位置而不是当前位置。正向是 y[i] 取自 x[src]，逆向要写回 x[src]。

做完之后是核对。不能只比最终输出，必须把三十四份轨迹逐字节比。原因是多个错误可能互相抵消，只比最终值会放过它们。我实测三十四份全过。

轨迹核对通过后，从 target.bin 反向撤销，得到候选票据。然后要过两道验证。第一道是自写算法正向还原出 target，一样。第二道是用 Unicorn 执行原始程序，让它自己算一遍，结果也等于 target。三重一致之后才敢信。

最后跑原程序，命令是把票据当参数传进去，输出 EREBOS 那行和 flag，退出码零。对照组是把全零票据传进去，程序输出 loom remains silent，退出码一。这个对照很重要，它证明走的是成功路径，不是撞运气。

映射方式：必须遍历 PT_LOAD 段，用 p_offset 定位文件内容、p_vaddr 定位加载位置，不能用"基址加虚拟地址"的方式去读文件。按 vaddr 读会拿到全零且不报错，调用链静默失败。栈准备：设好 RSP 之后在栈顶写一个不可达的返回地址，让函数执行到 ret 时停下来，然后从 RAX 取返回值。

```
from elftools.elf.elffile import ELFFile
from unicorn import *
from unicorn.x86_const import *
import struct

IMG = "loom"
CTX_ADDR = 0x4080C0
RET_MAGIC = 0x4000000

def load_image():
    """按 PT_LOAD 段映射，返回 (uc, 段列表)"""
    emu = Uc(UC_ARCH_X86, UC_MODE_64)
    emu.mem_map(0x400000, 0x200000)
    emu.mem_map(0x1000000, 0x200000)
    emu.mem_map(0x2000000, 0x100000)
    segs = []
    fh = open(IMG, "rb")
    elf = ELFFile(fh)
    for seg in elf.iter_segments():
        if seg["p_type"] != "PT_LOAD":
            continue
        emu.mem_write(seg["p_vaddr"], seg.data())
        segs.append((seg["p_offset"], seg["p_vaddr"], seg["p_filesz"]))
    fh.close()
    return emu, segs

def invoke(emu, entry, argv):
    """准备栈帧后调用，返回 RAX"""
    base_sp = 0x11FFF08
    emu.reg_write(UC_X86_REG_RSP, base_sp)
    emu.mem_write(base_sp, struct.pack("<Q", RET_MAGIC))
    regs = (UC_X86_REG_RDI, UC_X86_REG_RSI, UC_X86_REG_RDX,
            UC_X86_REG_RCX, UC_X86_REG_R8, UC_X86_REG_R9)
    for r, v in zip(regs, argv):
        emu.reg_write(r, v)
    emu.emu_start(entry, RET_MAGIC)
    return emu.reg_read(UC_X86_REG_RAX)

def gen_ctx(emu, key32):
    emu.mem_write(0x2000000, key32)
    invoke(emu, 0x402E80, (CTX_ADDR, 0x2000000))
    return bytes(emu.mem_read(CTX_ADDR, 0x108090))

def run_rounds(emu, key32):
    emu.mem_write(0x2000000, key32)
    invoke(emu, 0x403CA0, (0x2000000, 0x1000000, CTX_ADDR))
    digest = bytes(emu.mem_read(0x1000000, 32))
    history = bytes(emu.mem_read(0x1000100, 0x440))
    return digest, history

# 34 步校验：18 次 A + 16 次 S 交替
def verify_trace(history, ctx):
    cur = bytes(32)
    step = 0
    for ri in range(18):
        cur = apply_affine(ri, cur, ctx, invert=False)
        assert cur == history[step*32 : step*32+32], f"A{ri} 不一致"
        step += 1
        if 0 < ri < 17:
            cur = apply_sbox(ri-1, cur, ctx, invert=False)
            assert cur == history[step*32 : step*32+32], f"S{ri-1} 不一致"
            step += 1
    return step

emu, segs = load_image()
ctx = gen_ctx(emu, bytes(32))
got, hist = run_rounds(emu, bytes(32))
n = verify_trace(hist, ctx)

tgt = open("target.bin", "rb").read()
cand = invert_chain(tgt, ctx)
assert forward_chain(cand, ctx) == tgt

emu2, _ = load_image()
ctx2 = gen_ctx(emu2, cand)
final, _ = run_rounds(emu2, cand)
assert final == tgt
```

flag 值：flag{erebos_9c8d2437077c0b8cdf6f3d6400218c793e49e3db5461ea79}
