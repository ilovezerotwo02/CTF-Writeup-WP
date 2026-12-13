# DEAD LETTER（第17题 Pwn）

这个程序的保护开得比较全，Full RELRO、Canary、NX、PIE 全在。启动时还通过 prctl 装了一个 seccomp 过滤器，白名单里只有 open、openat、read、write 和 exit，没有 execve。所以这题的目标不是拿 shell，而是读 /flag。

程序维护三张表，ptr、saved_ptr 和 size，对外提供三个操作。archive 把当前指针备份到 saved_ptr。compact 申请一块新内存、把内容拷过去、释放老的、把 ptr 换成新的，同时更新 size，但不动 saved_ptr。reopen 则把 ptr 改回 saved_ptr。

单看每个操作都没有问题，组合起来就是 UAF。先 archive 让 saved_ptr 和 ptr 指向同一块，再 compact 让 ptr 换成新的、老块被释放，最后 reopen 把 ptr 指回那块已经被 free 的内存。此时 size 仍然是压缩之前的大值，而 ptr 指向的是一块已经被 tcache 回收的小 chunk。于是这个程序的 revise 操作，也就是按 size 往 ptr 写内容，就变成了对已释放块的可控长度写入，这是 tcache poisoning 的标准起手式。

第二个漏洞是格式化字符串。程序有个 memo 函数，把用户可控的字符串直接当格式串传给 printf，后面还带了四个额外参数。我实测第 2 个格式符拿到的是 note 的堆指针，第 8 个是 main 的栈帧基址，第 13 个是 main 的返回地址，减去 libc 的固定偏移 0x29d90 就是 libc 基址。一次 memo 调用就把堆、栈、libc 三样全泄露了，不需要任何爆破。

利用的走法是先让 tcache 的 0x210 链里塞进两个 chunk，然后 compact 释放目标块，reopen 把指针指回去，revise 覆写该块的 fd 指针指向想要写的地址。接下来两次 malloc 各弹出一个，第三次 malloc 就返回了目标地址。有了任意写之后，把栈上的 ROP 链写好，再改掉 main 的返回地址跳过去。

ROP 链的内容受 seccomp 限制，只能拼 open、read、write 这条线。pop rdi 接上字符串 /flag 调用 open，把返回的文件描述符给 read 的第一个参数，读进一块可写内存，再用 write 输出。整条链全部落在白名单里。

本地验证：附件给了对应的 libc.so.6 和 ld-linux，用 patchelf 把解释器和 rpath 换掉之后在本地跑，五次全部稳定出 flag，然后才去打远程的 47.97.162.3:54872。

 saved_ptr 不跟着 compact 更新这一条。如果把 compact 里的 saved_ptr 也一起更新，UAF 就不存在了。反过来想，这个 bug 之所以能成立，正是因为备份和更新被拆成了两个语义上独立、实际上耦合的操作。

```python
from pwn import *

io = remote("47.97.162.3", 54872)

def leak():
    memo(b"%2$p|%8$p|%13$p")
    line = io.recvline().strip()
    heap, stack, ret = [int(x, 16) for x in line.split(b"|")]
    return heap, stack, ret - 0x29d90

def make_uaf(i):
    archive(i)
    compact(i, 0x500)
    reopen(i)

def poison(i, target):
    revise(i, p64(target))

pop_rdi = libc + 0x2a3e5
pop_rsi = libc + 0x2be51
pop_rdx = libc + 0x796a2
rop = flat([
    pop_rdi, next(libc.search(b"/flag")),
    pop_rsi, 0, pop_rdx, 0,
    libc.sym["open"],
    pop_rdi, 3, pop_rsi, buf, pop_rdx, 0x100,
    libc.sym["read"],
    pop_rdi, 1, pop_rsi, buf, pop_rdx, 0x100,
    libc.sym["write"],
])
print(io.recvall())
```

flag 值：flag{5334d6b3-de75-4132-9273-33384866e881}
