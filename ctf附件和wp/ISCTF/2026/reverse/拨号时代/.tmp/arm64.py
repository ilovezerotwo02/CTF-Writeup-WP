"""Minimal AArch64 interpreter, enough to run dsp_handler.bin.

Instructions are taken from the llvm-objdump -d listing (mnemonic + operands),
so only the encodings that actually appear need semantics.
"""
import re
import struct

M32 = 0xffffffff
M64 = 0xffffffffffffffff


def s32(x):
    x &= M32
    return x - (1 << 32) if x & 0x80000000 else x


def s64(x):
    x &= M64
    return x - (1 << 64) if x & (1 << 63) else x


class Mem:
    def __init__(self):
        self.regions = []  # (base, bytearray)

    def add(self, base, size):
        b = bytearray(size)
        self.regions.append((base, b))
        return b

    def _find(self, addr):
        for base, buf in self.regions:
            if base <= addr < base + len(buf):
                return base, buf
        raise MemoryError('bad addr 0x%x' % addr)

    def rd(self, addr, size):
        base, buf = self._find(addr)
        o = addr - base
        if o + size > len(buf):
            raise MemoryError('oob read 0x%x' % addr)
        return int.from_bytes(buf[o:o + size], 'little')

    def wr(self, addr, size, val):
        base, buf = self._find(addr)
        o = addr - base
        if o + size > len(buf):
            raise MemoryError('oob write 0x%x' % addr)
        if isinstance(val, (bytes, bytearray)):
            buf[o:o + size] = val[:size]
        else:
            buf[o:o + size] = (val & ((1 << (8 * size)) - 1)).to_bytes(size, 'little')


def split_ops(s):
    out, depth, cur = [], 0, ''
    for ch in s:
        if ch in '[{':
            depth += 1
        elif ch in ']}':
            depth -= 1
        if ch == ',' and depth == 0:
            out.append(cur.strip())
            cur = ''
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out


NUM = re.compile(r'^-?(0x[0-9a-fA-F]+|\d+)$')


def num(t):
    t = t.strip()
    if t.startswith('#'):
        t = t[1:]
    if ' ' in t:
        t = t.split()[-1]
        if t.startswith('#'):
            t = t[1:]
    return int(t, 0)


class CPU:
    def __init__(self, mem, prog, entry):
        self.mem = mem
        self.prog = prog
        self.idx = {a: i for i, (a, _, _) in enumerate(prog)}
        self.pc = entry
        self.X = [0] * 32
        self.SP = 0
        self.V = [[0, 0, 0, 0] for _ in range(32)]
        self.N = self.Z = self.C = self.Vf = 0
        self.ret_sentinel = None

    # ---- register helpers
    def get(self, name):
        n = name.strip()
        if n == 'sp':
            return self.SP
        if n in ('wzr', 'xzr'):
            return 0
        m = re.fullmatch(r'([wx])(\d+)', n)
        if m:
            v = self.X[int(m.group(2))]
            return v & M32 if m.group(1) == 'w' else v
        raise ValueError('reg ' + n)

    def set(self, name, val):
        n = name.strip()
        if n == 'sp':
            self.SP = val & M64
            return
        if n in ('wzr', 'xzr'):
            return
        m = re.fullmatch(r'([wx])(\d+)', n)
        if m:
            if m.group(1) == 'w':
                self.X[int(m.group(2))] = val & M32
            else:
                self.X[int(m.group(2))] = val & M64
            return
        raise ValueError('reg ' + n)

    # ---- flags
    def nz(self, res, bits):
        res &= (1 << bits) - 1
        self.N = 1 if res >> (bits - 1) else 0
        self.Z = 1 if res == 0 else 0
        return res

    def add_flags(self, a, b, bits=32, carry=0):
        mask = (1 << bits) - 1
        r = (a + b + carry)
        self.C = 1 if r > mask else 0
        rf = r & mask
        sa, sb, sr = (a >> (bits - 1)) & 1, (b >> (bits - 1)) & 1, (rf >> (bits - 1)) & 1
        self.Vf = 1 if (sa == sb and sr != sa) else 0
        return self.nz(rf, bits)

    def sub_flags(self, a, b, bits=32, carry=1):
        mask = (1 << bits) - 1
        a &= mask
        b &= mask
        r = a + ((~b) & mask) + carry
        self.C = 1 if r > mask else 0
        rf = r & mask
        sa, sb, sr = (a >> (bits - 1)) & 1, (b >> (bits - 1)) & 1, (rf >> (bits - 1)) & 1
        self.Vf = 1 if (sa != sb and sr != sa) else 0
        return self.nz(rf, bits)

    def cond(self, c):
        c = c.strip()
        return {
            'eq': self.Z == 1, 'ne': self.Z == 0,
            'hs': self.C == 1, 'cs': self.C == 1,
            'lo': self.C == 0, 'cc': self.C == 0,
            'hi': self.C == 1 and self.Z == 0,
            'ls': self.C == 0 or self.Z == 1,
            'mi': self.N == 1, 'pl': self.N == 0,
            'vs': self.Vf == 1, 'vc': self.Vf == 0,
            'ge': self.N == self.Vf, 'lt': self.N != self.Vf,
            'gt': self.Z == 0 and self.N == self.Vf,
            'le': not (self.Z == 0 and self.N == self.Vf),
            'al': True,
        }[c]

    # ---- memory operand parsing: [xN, #imm] | [xN, xM] | [xN, xM, lsl #2] | [xN, wM, uxtw] |
    #      [xN] | [sp, #imm] | [xN], #imm  | [xN, #imm]!
    def addr_of(self, memop):
        s = memop.strip()
        post = pre = None
        if s.endswith('!'):
            s = s[:-1]
            pre = True
        m = re.match(r'^\[(.*)\]\s*,\s*(#?-?0x[0-9a-f]+|-?\d+)$', s)
        if m:
            inner, post = m.group(1), num(m.group(2))
            post = (post, 0)
        else:
            m = re.match(r'^\[(.*)\]$', s)
            if not m:
                raise ValueError('mem ' + memop)
            inner = m.group(1)
        parts = split_ops(inner)
        base = self.get(parts[0])
        off = 0
        if len(parts) >= 2:
            p = parts[1].strip()
            if NUM.match(p.replace('#', '')):
                off = num(p)
            else:
                vm = self.get(p)
                if len(parts) >= 3:
                    sh = parts[2].strip()
                    if sh.startswith('lsl'):
                        off = vm << num(sh.split()[1])
                    elif sh.startswith('uxtw'):
                        off = vm & M32
                        if '#' in sh:
                            off <<= num(sh.split('#')[1])
                    elif sh.startswith('sxtw'):
                        off = s32(vm)
                    else:
                        off = vm
                else:
                    off = vm
        addr = (base + off) & M64
        return addr, post

    # ---- vector helpers
    def vb(self, n):
        """vector as 16 bytes little-endian"""
        lanes = self.V[n]
        return b''.join((l & M32).to_bytes(4, 'little') for l in lanes)

    def set_vb(self, n, bs):
        self.V[n] = [int.from_bytes(bs[i:i + 4], 'little') for i in range(0, 16, 4)]

    def run(self, maxsteps=200_000_000, trace=None):
        steps = 0
        while True:
            if self.pc == self.ret_sentinel:
                return
            if self.pc not in self.idx:
                raise RuntimeError('pc out of code 0x%x' % self.pc)
            i = self.idx[self.pc]
            addr, mn, ops = self.prog[i]
            nxt = addr + 4
            steps += 1
            if steps > maxsteps:
                raise RuntimeError('step limit')
            jumped = self.exec_one(mn, ops, addr)
            if jumped is None:
                self.pc = nxt
            elif jumped == 'ret':
                return
            elif jumped == 'exit':
                return
            else:
                self.pc = jumped
            if self.pc == 0:
                return

    def exec_one(self, mn, ops, addr):
        mem = self.mem
        # ---------- branches
        if mn == 'b':
            return num(ops[0].split()[0])
        if mn.startswith('b.'):
            return num(ops[0].split()[0]) if self.cond(mn[2:]) else None
        if mn == 'cbz':
            return num(ops[1].split()[0]) if self.get(ops[0]) == 0 else None
        if mn == 'cbnz':
            return num(ops[1].split()[0]) if self.get(ops[0]) != 0 else None
        if mn in ('tbz', 'tbnz'):
            bit = num(ops[1])
            v = self.get(ops[0])
            t = (v >> bit) & 1
            if (mn == 'tbz' and t == 0) or (mn == 'tbnz' and t == 1):
                return num(ops[2].split()[0])
            return None
        if mn == 'bl':
            self.set('x30', addr + 4)
            return num(ops[0].split()[0])
        if mn == 'ret':
            return self.get(ops[0]) if ops else self.get('x30')
        if mn == 'nop':
            return None
        if mn == 'br':
            return self.get(ops[0])
        # ---------- sp adjust
        if mn == 'sub' and ops[0].strip() == 'sp' and ops[1].strip() == 'sp':
            imm = num(ops[2])
            if len(ops) > 3 and 'lsl' in ops[3]:
                imm <<= num(ops[3].split()[1])
            self.SP = (self.SP - imm) & M64
            return None
        if mn == 'add' and ops[0].strip() == 'sp' and ops[1].strip() == 'sp':
            imm = num(ops[2])
            if len(ops) > 3 and 'lsl' in ops[3]:
                imm <<= num(ops[3].split()[1])
            self.SP = (self.SP + imm) & M64
            return None
        # ---------- mov / movk / movz / movn
        if mn == 'mov':
            d, s = ops[0].strip(), ops[1].strip()
            if s.startswith('#'):
                self.set(d, num(s))
            else:
                self.set(d, self.get(s))
            return None
        if mn == 'movz':
            self.set(ops[0], num(ops[1]) << (num(ops[3]) if len(ops) > 2 else 0))
            return None
        if mn == 'movn':
            bits = 32 if ops[0].strip().startswith('w') else 64
            self.set(ops[0], (~(num(ops[1]) << (num(ops[3]) if len(ops) > 2 else 0))) & ((1 << bits) - 1))
            return None
        if mn == 'movk':
            sh = num(ops[2])
            d = ops[0].strip()
            bits = 32 if d.startswith('w') else 64
            cur = self.get(d)
            mask = 0xffff << sh
            self.set(d, (cur & ~mask & ((1 << bits) - 1)) | ((num(ops[1]) << sh) & mask))
            return None
        if mn == 'movi':
            vd = ops[0].split('.')[0]
            lanes = len(self.V[int(vd[1:])])
            imm = num(ops[1])
            self.V[int(vd[1:])] = [imm & M32] * 4
            return None
        if mn == 'mvn':
            bits = 32 if ops[0].strip().startswith('w') else 64
            self.set(ops[0], (~self.get(ops[1])) & ((1 << bits) - 1))
            return None
        if mn == 'neg':
            bits = 32 if ops[0].strip().startswith('w') else 64
            self.set(ops[0], (-self.get(ops[1])) & ((1 << bits) - 1))
            return None
        # ---------- adr / adrp
        if mn == 'adr':
            self.set(ops[0], num(ops[1].split()[0]))
            return None
        if mn == 'adrp':
            self.set(ops[0], num(ops[1].split()[0]))
            return None
        # ---------- arithmetic
        if mn in ('add', 'sub', 'and', 'orr', 'eor', 'bic') and ops[0].strip().startswith('v') and '.' in ops[0]:
            return self._logic(mn if mn in ('and', 'orr', 'eor', 'bic') else mn, ops)
        if mn in ('add', 'adds', 'sub', 'subs', 'cmp', 'cmn'):
            return self._arith(mn, ops)
        if mn in ('and', 'ands', 'orr', 'eor', 'bic', 'bics', 'tst'):
            return self._logic(mn, ops)
        if mn in ('lsl', 'lsr', 'asr', 'ror'):
            return self._shift(mn, ops)
        if mn in ('mul', 'madd', 'umull', 'umaddl', 'msub'):
            return self._mul(mn, ops)
        if mn in ('ubfx', 'ubfiz', 'sbfx', 'sbfiz'):
            return self._bfx(mn, ops)
        if mn == 'rev16':
            v = self.get(ops[1])
            r = ((v & 0xff) << 8) | ((v >> 8) & 0xff) | ((v & 0xff0000) << 8) | ((v >> 8) & 0xff0000)
            self.set(ops[0], r & M32)
            return None
        if mn == 'csel':
            self.set(ops[0], self.get(ops[1]) if self.cond(ops[3]) else self.get(ops[2]))
            return None
        if mn == 'cset':
            self.set(ops[0], 1 if self.cond(ops[1]) else 0)
            return None
        if mn == 'ccmp':
            self._ccmp(ops)
            return None
        # ---------- loads / stores (scalar)
        if mn in ('ldr', 'ldrb', 'ldrh', 'ldur', 'ldurb', 'ldurh', 'ldrsw'):
            return self._load(mn, ops)
        if mn in ('str', 'strb', 'strh', 'stur', 'sturb', 'sturh'):
            return self._store(mn, ops)
        if mn in ('ldp', 'stp'):
            return self._pair(mn, ops)
        # ---------- vector
        if mn in ('eor', 'orr', 'and', 'bic', 'add') and ops[0].strip()[:1] in 'vq':
            return self._vec_logic(mn, ops)
        if mn in ('dup', 'ext', 'ushl', 'shl', 'cmeq', 'ld1', 'fmov'):
            return self._vec(mn, ops)
        raise NotImplementedError(mn + ' ' + ','.join(ops))


    def _shifted(self, tok, ops, i, bits):
        """解析第 i 个操作数，及其后可选得移位后缀（ops[i+1] 形如 'lsl #12'）。
        返回 (value, next_index)。"""
        v = self.get(tok) if not NUM.match(tok.replace('#', '')) else num(tok)
        nxt = i + 1
        if nxt < len(ops):
            s = ops[nxt].strip()
            m = re.match(r'^(lsl|lsr|asr|ror)\s+#?([^\s,]+)$', s)
            if m:
                kind, amt = m.group(1), num(m.group(2))
                mask = (1 << bits) - 1
                if kind == 'lsl':
                    v = (v << amt) & mask
                elif kind == 'lsr':
                    v = (v & mask) >> amt
                elif kind == 'asr':
                    sv = v & mask
                    if sv & (1 << (bits - 1)):
                        sv -= (1 << bits)
                    v = (sv >> amt) & mask
                else:
                    amt &= (bits - 1)
                    v &= mask
                    v = ((v >> amt) | (v << (bits - amt))) & mask if amt else v
                nxt += 1
        return v, nxt

    # ---------------------------------------------------------------- helpers
    def _src(self, tok):
        t = tok.strip()
        if t.startswith('#'):
            return num(t), True
        if NUM.match(t):
            return num(t), True
        if 'lsl' in t or 'lsr' in t or 'asr' in t or 'ror' in t:
            p = t.split()
            v = self.get(p[0])
            sh = num(p[2])
            if p[1] == 'lsl':
                return v << sh, False
            if p[1] == 'lsr':
                return v >> sh, False
            if p[1] == 'asr':
                return s64(v) >> sh, False
            return ((v >> sh) | (v << (64 - sh))) & M64, False
        return self.get(t), False

    def _arith(self, mn, ops):
        dst = ops[0].strip()
        bits = 32 if (dst.startswith('w')) else 64
        sh = 0
        if mn in ('cmp', 'cmn'):
            bits = 32 if ops[0].strip().startswith('w') else 64
            a = self.get(ops[0])
            b, _ = self._shifted(ops[1], ops, 1, bits)
            if mn == 'cmp':
                self.sub_flags(a, b, bits)
            else:
                self.add_flags(a, b, bits)
            return None
        if mn == 'sub':
            # register or immediate
            a = self.get(ops[1])
            if ops[1].strip() == 'sp':
                bits = 64
            if dst == 'sp':
                bits = 64
            b, _ = self._shifted(ops[2], ops, 2, bits)
            r = (a - b) & ((1 << bits) - 1)
            self.set(dst, r)
            return None
        if mn == 'add':
            a = self.get(ops[1])
            if ops[1].strip() == 'sp' or dst == 'sp':
                bits = 64
            b, _ = self._shifted(ops[2], ops, 2, bits)
            self.set(dst, (a + b) & ((1 << bits) - 1))
            return None
        a = self.get(ops[1])
        b, _ = self._shifted(ops[2], ops, 2, bits)
        if mn == 'subs':
            r = self.sub_flags(a, b, bits)
        else:
            r = self.add_flags(a, b, bits)
        self.set(dst, r)
        return None

    def _logic(self, mn, ops):
        dst = ops[0].strip()
        if dst.startswith('v'):
            vd = int(dst.split('.')[0][1:])
            vn = int(ops[1].split('.')[0][1:])
            vm = int(ops[2].split('.')[0][1:])
            sz = dst.split('.')[1] if '.' in dst else '16b'
            a, b = self.V[vn], self.V[vm]
            if mn == 'eor':
                self.V[vd] = [(a[k] ^ b[k]) & M32 for k in range(4)]
            elif mn == 'orr':
                self.V[vd] = [(a[k] | b[k]) & M32 for k in range(4)]
            elif mn == 'and':
                self.V[vd] = [(a[k] & b[k]) & M32 for k in range(4)]
            elif mn == 'bic':
                self.V[vd] = [(a[k] & ~b[k]) & M32 for k in range(4)]
            elif mn == 'add':
                self.V[vd] = [(a[k] + b[k]) & M32 for k in range(4)]
            else:
                raise NotImplementedError('vec ' + mn)
            return None
        if mn in ('tst',):
            a = self.get(ops[0])
            bits = 32 if ops[0].strip().startswith('w') else 64
            b, _ = self._src(ops[1])
            self.nz(a & b, bits)
            return None
        if ops[0].strip().startswith('v') or dst.startswith('v'):
            raise NotImplementedError('vector logic')
        bits = 32 if dst.startswith('w') else 64
        mask = (1 << bits) - 1
        a = self.get(ops[1])
        b, isimm = self._shifted(ops[2], ops, 2, bits)
        if mn in ('and', 'ands'):
            r = a & b
        elif mn == 'orr':
            r = a | b
        elif mn == 'eor':
            r = a ^ b
        elif mn == 'bic':
            r = a & ~b
        elif mn == 'bics':
            r = a & ~b
        r &= mask
        if mn in ('ands', 'bics'):
            self.nz(r, bits)
        if dst == 'wzr' or dst == 'xzr':
            return None
        self.set(dst, r)
        return None

    def _shift(self, mn, ops):
        dst = ops[0].strip()
        bits = 32 if dst.startswith('w') else 64
        mask = (1 << bits) - 1
        a = self.get(ops[1]) & mask
        b, _ = self._src(ops[2])
        sh = b & (bits - 1) if not isinstance(b, int) or True else b
        sh = b & (bits - 1)
        if mn == 'lsl':
            r = (a << sh) & mask
        elif mn == 'lsr':
            r = a >> sh
        elif mn == 'asr':
            r = (s64(a) >> sh) & mask
        else:  # ror
            sh &= (bits - 1)
            r = ((a >> sh) | (a << (bits - sh))) & mask if sh else a
        self.set(dst, r)
        return None

    def _mul(self, mn, ops):
        if mn == 'umull':
            self.set(ops[0], (self.get(ops[1]) & M32) * (self.get(ops[2]) & M32))
            return None
        if mn == 'umaddl':
            self.set(ops[0], (self.get(ops[1]) & M32) * (self.get(ops[2]) & M32) + self.get(ops[3]))
            return None
        dst = ops[0].strip()
        bits = 32 if dst.startswith('w') else 64
        if mn == 'mul':
            self.set(dst, (self.get(ops[1]) * self.get(ops[2])) & ((1 << bits) - 1))
        elif mn == 'madd':
            self.set(dst, (self.get(ops[1]) * self.get(ops[2]) + self.get(ops[3])) & ((1 << bits) - 1))
        elif mn == 'msub':
            self.set(dst, (self.get(ops[3]) - self.get(ops[1]) * self.get(ops[2])) & ((1 << bits) - 1))
        return None

    def _bfx(self, mn, ops):
        dst, src = ops[0].strip(), ops[1].strip()
        bits = 32 if dst.startswith('w') else 64
        mask = (1 << bits) - 1
        v = self.get(src)
        a, b = num(ops[2]), num(ops[3])
        if mn == 'ubfx':
            r = (v >> a) & ((1 << b) - 1)
        elif mn == 'sbfx':
            r = (s64(v) >> a) & ((1 << b) - 1)
            if (r >> (b - 1)) & 1:
                r |= mask ^ ((1 << b) - 1)
        elif mn == 'ubfiz':
            r = ((v & ((1 << b) - 1)) << a) & mask
        else:
            r = ((v & ((1 << b) - 1)) << a) & mask
        self.set(dst, r & mask)
        return None

    def _ccmp(self, ops):
        cond = ops[3]
        if self.cond(cond):
            bits = 32 if ops[0].strip().startswith('w') else 64
            b = ops[1].strip()
            bv = num(b) if b.startswith('#') else self.get(b)
            self.sub_flags(self.get(ops[0]), bv, bits)
        else:
            self.N = (num(ops[2]) >> 3) & 1
            self.Z = (num(ops[2]) >> 2) & 1
            self.C = (num(ops[2]) >> 1) & 1
            self.Vf = num(ops[2]) & 1



    @staticmethod
    def _merge_post(ops):
        """split_ops 会把 '[x10], #0x1' 拆开；这里把后索引重新并回 memop。"""
        if len(ops) >= 3 and ops[1].strip().startswith('[') \
                and ops[1].strip().endswith(']') and ops[2].strip().startswith('#'):
            return [ops[0], ops[1].strip() + ', ' + ops[2].strip()] + list(ops[3:])
        return ops

    @staticmethod
    def _postbase(memop):
        """从 '[x10], #0x1' 里取出基址寄存器名 'x10'。"""
        inner = memop.strip()
        i = inner.find(']')
        return inner[1:i].split(',')[0].strip()

    def _load(self, mn, ops):
        dst = ops[0].strip()
        ops = self._merge_post(ops)
        addr, post = self.addr_of(ops[1])
        size = {'ldr': 8, 'ldur': 8, 'str': 8}.get(mn, 8)
        if dst.startswith('w'):
            size = 4 if mn in ('ldr', 'ldur') else size
        if mn in ('ldrb', 'ldurb'):
            size = 1
        if mn in ('ldrh', 'ldurh'):
            size = 2
        if dst.startswith('x') and mn in ('ldr', 'ldur'):
            size = 8
        if dst.startswith('b') and dst[1:].isdigit():
            val = mem_rd(self, addr, 1)
            self.V[int(dst[1:])][0] = (self.V[int(dst[1:])][0] & ~0xff) | val
            if post:
                self.set(self._postbase(ops[1]), (addr + post[0]) & M64)
            return None
        if dst.startswith('b') and '.' not in dst:
            pass
        if dst.startswith('q') and dst[1:].isdigit():
            bs = bytes(mem_rd(self, addr + k, 1) for k in range(16))
            self.set_vb(int(dst[1:]), bs)
            return None
        if dst.startswith('d') and dst[1:].isdigit():
            bs = bytes(mem_rd(self, addr + k, 1) for k in range(8))
            self.V[int(dst[1:])][0] = int.from_bytes(bs[0:4], 'little')
            self.V[int(dst[1:])][1] = int.from_bytes(bs[4:8], 'little')
            return None
        val = mem_rd(self, addr, size)
        self.set(dst, val)
        if post:
            b = self._postbase(ops[1])
            self.set(b, (addr + post[0]) & M64)
        return None

    def _store(self, mn, ops):
        src = ops[0].strip()
        ops = self._merge_post(ops)
        addr, post = self.addr_of(ops[1])
        if mn in ('strb', 'sturb'):
            size = 1
        elif mn in ('strh', 'sturh'):
            size = 2
        elif src.startswith('w'):
            size = 4
        else:
            size = 8
        if src.startswith('q') and src[1:].isdigit():
            bs = self.vb(int(src[1:]))
            for k in range(16):
                mem_wr(self, addr + k, 1, bs[k])
            return None
        if src.startswith('d') and src[1:].isdigit():
            bs = self.vb(int(src[1:]))[:8]
            for k in range(8):
                mem_wr(self, addr + k, 1, bs[k])
            return None
        val = self.get(src)
        mem_wr(self, addr, size, val)
        if post:
            self.set(self._postbase(ops[1]), (addr + post[0]) & M64)
        return None

    def _pair(self, mn, ops):
        wb = ops[2].strip()
        pre = wb.endswith('!')
        addr, post = self.addr_of(wb)
        base = wb.split(',')[0].strip().lstrip('[').split(',')[0].strip()
        if post:
            base = wb.split(',')[0].strip().lstrip('[').strip()
        regs = [ops[0].strip(), ops[1].strip()]
        # determine element size
        if regs[0].startswith('q'):
            sz = 16
        elif regs[0].startswith('d'):
            sz = 8
        elif regs[0].startswith('x'):
            sz = 8
        elif regs[0].startswith('w'):
            sz = 4
        else:
            raise NotImplementedError('pair ' + regs[0])
        if mn == 'stp':
            for k, r in enumerate(regs):
                if r.startswith('q'):
                    bs = self.vb(int(r[1:]))
                    for j in range(16):
                        mem_wr(self, addr + k * sz + j, 1, bs[j])
                elif r.startswith('d'):
                    bs = self.vb(int(r[1:]))[:8]
                    for j in range(8):
                        mem_wr(self, addr + k * sz + j, 1, bs[j])
                else:
                    mem_wr(self, addr + k * sz, sz, self.get(r))
        else:
            for k, r in enumerate(regs):
                if r.startswith('q'):
                    bs = bytes(mem_rd(self, addr + k * sz + j, 1) for j in range(16))
                    self.set_vb(int(r[1:]), bs)
                elif r.startswith('d'):
                    bs = bytes(mem_rd(self, addr + k * sz + j, 1) for j in range(8))
                    self.V[int(r[1:])][0] = int.from_bytes(bs[0:4], 'little')
                    self.V[int(r[1:])][1] = int.from_bytes(bs[4:8], 'little')
                else:
                    self.set(r, mem_rd(self, addr + k * sz, sz))
        if post:
            self.set(base, addr + post[0])
        elif pre:
            self.set(base, addr)
        return None


    def _vec_logic(self, mn, ops):
        """向量 eor/orr/and/bic/add（16B 或 8B）。"""
        d = ops[0].strip()
        vd = int(re.match(r'[vq](\d+)', d).group(1))
        a = ops[1].strip()
        if a[:1] in 'vq':
            va = int(re.match(r'[vq](\d+)', a).group(1))
            bv = list(self.V[va])
        else:
            bv = None
        b = ops[2].strip() if len(ops) > 2 else None
        if b is None:
            bv2 = None
        elif b[:1] in 'vq':
            vb = int(re.match(r'[vq](\d+)', b).group(1))
            bv2 = list(self.V[vb])
        elif b.startswith('#'):
            imm = num(b) & M32
            bv2 = [imm] * 4
        else:
            bv2 = None
        out = []
        for k in range(4):
            x = bv[k] & M32 if bv else 0
            y = bv2[k] & M32 if bv2 else 0
            if mn == 'eor':
                r = x ^ y
            elif mn == 'orr':
                r = x | y
            elif mn == 'and':
                r = x & y
            elif mn == 'bic':
                r = x & (~y & M32)
            else:  # add
                r = (x + y) & M32
            out.append(r & M32)
        self.V[vd] = out
        return None

    def _vec(self, mn, ops):
        if mn == 'fmov':
            d, s = ops[0].strip(), ops[1].strip()
            if s.startswith('d'):
                n = int(s[1:])
                self.set(d, self.V[n][0] | (self.V[n][1] << 32))
            elif s.startswith('s'):
                n = int(s[1:])
                self.set(d, self.V[n][0])
            elif s.startswith('w') or s.startswith('x'):
                n = int(s[1:])
                self.V[n][0] = self.get(s) & M32
            return None
        if mn == 'dup':
            vd = int(ops[0].split('.')[0][1:])
            s = ops[1].strip()
            if s.endswith(']'):
                vn = int(re.match(r'[vq](\d+)', s).group(1))
                lane = int(re.search(r'\[(\d+)\]', s).group(1))
                val = self.V[vn][lane]
            else:
                val = self.get(s) & M32
            self.V[vd] = [val & M32] * 4
            return None
        if mn == 'ext':
            vd = int(ops[0].split('.')[0][1:])
            vn = int(ops[1].split('.')[0][1:])
            vm = int(ops[2].split('.')[0][1:])
            imm = num(ops[3])
            cat = self.vb(vn) + self.vb(vm)
            self.set_vb(vd, cat[imm:imm + 16])
            return None
        if mn == 'ushl':
            vd = int(ops[0].split('.')[0][1:])
            vn = int(ops[1].split('.')[0][1:])
            vm = int(ops[2].split('.')[0][1:])
            out = []
            for k in range(4):
                a = self.V[vn][k] & M32
                sh = self.V[vm][k] & 0xff
                if sh & 0x80:
                    sh -= 256
                    r = (a >> (-sh)) if -sh < 32 else 0
                else:
                    r = (a << sh) & M64 if sh < 32 else 0
                    r &= M32
                out.append(r & M32)
            self.V[vd] = out
            return None
        if mn == 'shl':
            vd = int(ops[0].split('.')[0][1:])
            vn = int(ops[1].split('.')[0][1:])
            imm = num(ops[2])
            self.V[vd] = [((self.V[vn][k] & M32) << imm) & M32 for k in range(4)]
            return None
        if mn == 'cmeq':
            vd = int(ops[0].split('.')[0][1:])
            vn = int(ops[1].split('.')[0][1:])
            imm = num(ops[2])
            self.V[vd] = [M32 if (self.V[vn][k] & M32) == imm else 0 for k in range(4)]
            return None
        if mn == 'ld1':
            m = re.match(r'\{\s*(v\d+)\.(\w+)\s*\}\s*\[(\d+)\]', ops[0])
            vd = int(m.group(1)[1:])
            lane = int(m.group(3))
            addr, _ = self.addr_of(ops[1])
            byte = mem_rd(self, addr, 1)
            cur = self.V[vd][lane // 4]
            sh = (lane % 4) * 8
            self.V[vd][lane // 4] = (cur & ~(0xff << sh)) | (byte << sh)
            return None
        raise NotImplementedError(mn)


def mem_rd(cpu, addr, size):
    return cpu.mem.rd(addr, size)


def mem_wr(cpu, addr, size, val):
    cpu.mem.wr(addr, size, val)


LINERE = re.compile(r'^\s*([0-9a-f]+):\s+\t?\s*([a-z][a-z0-9.]*)\s*(.*?)\s*$')


def parse(text, lo=None, hi=None):
    prog = []
    for line in text.splitlines():
        m = LINERE.match(line)
        if not m:
            continue
        addr = int(m.group(1), 16)
        if lo is not None and addr < lo:
            continue
        if hi is not None and addr >= hi:
            continue
        mn = m.group(2)
        rest = m.group(3)
        rest = rest.split('//')[0].strip()
        rest = re.sub(r'<[^>]*>', '', rest)
        rest = re.sub(r'\b0x([0-9a-f]+)\s+', lambda mm: '0x' + mm.group(1) + ' ', rest)
        ops = split_ops(rest) if rest else []
        prog.append((addr, mn, [o.strip() for o in ops]))
    return prog
