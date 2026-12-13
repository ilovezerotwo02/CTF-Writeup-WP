# 锈蚀的守门人（第4题 Reverse）

附件是一个 stripped、没有节表的 x86-64 ELF，三万五千字节。readelf -h 给出的入口是 0x408206，readelf -S 什么都不出，说明节表被抹掉了。这种程序用 objdump -d 默认是空的，得用 IDA 从入口点往下扒，或者用 objdump 加 -b binary -m i386:x86-64 --adjust-vma=0x400000 强行反汇编。

从入口往下看，逻辑很直白。先 read 最多六十四字节，然后校验前五字节是 SG40-，第六第七字节是两个十进制数字 a 和 b，第八字节 c 满足 c 等于 a 乘 b 加一对十取模，第九字节是减号，之后十三字节是十进制数字，解析成六十四位整数当作序列号。

所以输入形态是 SG40 减号 abc 减号 十三位数字。abc 这三位只是个装饰性的自洽校验，任意满足条件的三元组都能过，我取了 a 等于一、b 等于零、c 等于一。真正要解出来的秘密只有那个十三位序列号，空间是十的十三次方。

序列号解析完之后进入一个二十四轮的六十四位混合函数。初值是序列号异或一个常数当 x、另一个常数当 y。每轮先算 x 加轮常数、循环左移若干位得到 t，然后查一张四千零九十六项的表，下标是 t 右移八位取低十二位，用查表结果和 t、y 异或得到新的 y，x 换成原来的 y。

这张表在文件偏移 0x1cd，四千零九十六项，每项八字节。我用初值常量的字节序列在文件里搜，定位到 0x833c 和 0x8349，中间检查的常量在 0x1c5，表紧跟在后面，这几个偏移都挨着，说明常量池和表是一起放的。二十四个轮常量和二十四个移位量也全部能在文件里搜到，一个不缺。

第十二轮之后有个中途检查。跑完十二轮，程序比对 y 右移三十一位再异或 x 是否等于某个定值。这个检查覆盖了 x 的完整六十四位和 y 的高三十三位，合计九十七位约束。而序列号只有二的四十三点二次方种可能，命中概率约二的负五十四次方。也就是说整个空间里大概只有零个或一个解，暴力枚举不会有假阳性需要人工筛。

我在模型上犯过一个错。第一版把检查写在循环内部的 if i 等于十一那个分支，也就是跑完第十一轮、正要进第十二轮之前。这样拿已知的正确序列号回测，算出来是 0x454bb7769893f079，和目标对不上。改成循环跑满十二轮之后再检查，立刻得到 0xaedeefdc783e82bd，完全吻合。

模型写错时，跑完整个空间只会得到无解，没有任何提示。所以枚举前必须用已知点做回归验证：把二十四轮每轮结束的检查值全打印出来，看哪一轮等于目标。

模型确定后是算力问题。

Python 纯解释跑，实测每秒五万次，跑完要六年多。改用 C 加二十个线程，速度到每秒六亿九千万次，是 Python 的一万三千八百倍，但跑完仍要四小时。

再往上走只能靠 GPU。这台机器有 RTX 4060 Laptop。装 cupy-cuda12x 之后发现本机没有 CUDA Toolkit，CuPy 报找不到头文件。解法是不装完整的 Toolkit，只装两个 pip 运行库，也就是 nvidia-cuda-runtime-cu12 和 nvidia-cuda-nvrtc-cu12，然后把 site-packages 里 nvidia 目录下的头文件和动态库软链到一个假的 CUDA 根目录，再设环境变量 CUDA_PATH 指过去。五分钟就能配好，不用等一点五 G 的完整包下载。

第一版内核用全局内存查表，速度三点四 G。瓶颈很明显，每个候选要做十二次全局内存随机访问，两千多个并发 warp 全在抢 L2。第二版把那张三十二 K 的表整个放进共享内存，查表延迟从两百个周期降到二十个，速度到八点六 G，是 C 版的十二点五倍、Python 的十七万倍。跑完十的十三次方约二十分钟。

内核必须写成 grid-stride loop。第一版写成每个线程只处理一个候选就 return，kernel 启动开销占了大头。改成循环处理多个候选之后吞吐又涨了一倍多。

最终的序列号是 SG40 减号 123 减号 9876913491241。用 Unicorn 原样执行附件验证，错误的序列号输出为空、一次 write 都没有，正确的输出三行，第一行是欢迎语、第二行是 VAULT OPEN 加 flag、第三行是换行，退出码零。

```
KC = (
    "E6EEAA7F349FCD1A:21,61FAAE16C0EA087F:49,61C52E9F4222ED15:53,"
    "E5FF391490CCD1B4:26,3C5D947CF78E5E46:54,331F6FFBD8B248A8:46,"
    "18F28C34E5EEF80A:10,3B1AA4922886F35B:61,5C8EA6F55113069A:50,"
    "F99F644E8937AF30:15,5A784B7650C55F53:41,F53B1641FC454C6D:39,"
    "81E779AE84A3028B:30,79F0C88BDD1CC7B7:59,E49085280E0B4C80:35,"
    "E694EE3BD917C6CF:58,DFFD0B775696D9D9:44,9BD41FCCC83DE74F:33,"
    "ED379D702D0E335A:23,F49451AAE3A25DD4:28,0F4A0F2D7F1B0788:18,"
    "3E2ACFEEC68DFD8D:10,99AAFC8E6E9A7730:9,ED7B93294D5CEF0E:13"
)

def parse_rounds(spec):
    out = []
    for item in spec.split(","):
        h, r = item.split(":")
        out.append((int(h, 16), int(r)))
    return out

RND = parse_rounds(KC)

def make_kernel():
    segs = []
    for c, s in RND:
        segs.append(
            "  tt = x + 0x%016xULL;" % c +
            " tt = (tt << %d) | (tt >> %d);" % (s, 64 - s) +
            " nv = tt ^ sh[(tt >> 8) & 0xfff] ^ y;" +
            " x = y; y = nv;")
    half = len(RND) // 2
    src = (
        'extern "C" __global__ void hunt(unsigned long long *tbl,'
        ' unsigned long long lo, unsigned long long n,'
        ' unsigned long long *ans){'
        '__shared__ unsigned long long sh[4096];'
        'for(int i=threadIdx.x;i<4096;i+=blockDim.x) sh[i]=tbl[i];'
        '__syncthreads();'
        'unsigned long long st=(unsigned long long)gridDim.x*blockDim.x;'
        'unsigned long long p=lo+blockIdx.x*(unsigned long long)blockDim.x+threadIdx.x;'
        'for(;p<lo+n;p+=st){'
        'if(ans[1]) return;'
        'unsigned long long x,y,tt,nv;'
        'x=p^0x5B51B4A028E148A1ULL; y=0xD6A4851ACF0B8F2EULL;'
        + "".join(segs[:half]) +
        'if(((y>>31)^x)!=0xAEDEEFDC783E82BDULL) continue;'
        + "".join(segs[half:]) +
        'if(atomicCAS(&ans[1],0ULL,1ULL)==0) ans[0]=p;'
        'return;}}'
    )
    return src

def solve_serial(kern, tbl, ans, total, chunk, grid, blk):
    for base in range(0, total, chunk):
        kern((grid,), (blk,), (tbl, base, min(chunk, total - base), ans))
        cp.cuda.runtime.deviceSynchronize()
        if int(ans[1]):
            return int(ans[0])
    return None

def feed(ser):
    """把序列号送进原程序"""
    emu = Uc(UC_ARCH_X86, UC_MODE_64)
    emu.mem_map(0x400000, 0x10000)
    emu.mem_write(0x400000, open("gatekeeper.elf", "rb").read())
    emu.mem_map(0x70000000, 0x20000)
    emu.reg_write(UC_X86_REG_RSP, 0x70010000)
    inp = ("SG40-123-%013d" % ser).encode()
    sink = bytearray()

    def cb(uc, addr, sz, ud):
        if addr == 0x408252:
            dst = uc.reg_read(UC_X86_REG_RSI)
            ln = uc.reg_read(UC_X86_REG_RDX)
            uc.mem_write(dst, inp[:ln] + b"\0" * (ln - len(inp)))
            uc.reg_write(UC_X86_REG_RAX, len(inp))
        elif addr in (0x4089C0, 0x4089E2, 0x408A06):
            src = uc.reg_read(UC_X86_REG_RSI)
            ln = uc.reg_read(UC_X86_REG_RDX)
            sink.extend(uc.mem_read(src, ln))
            uc.reg_write(UC_X86_REG_RAX, ln)
        elif addr in (0x408A1C, 0x408A56):
            uc.emu_stop()

    emu.hook_add(UC_HOOK_CODE, cb)
    emu.emu_start(0x408206, 0, count=300000)
    return bytes(sink)
```

flag 值：flag{66004f2024f9103441644a2c}
