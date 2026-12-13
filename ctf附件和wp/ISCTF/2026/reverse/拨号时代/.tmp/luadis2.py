"""精确的 Lua 5.4 字节码反汇编（修正字段位宽与作用域）。"""
import struct
import sys

sys.stdout.reconfigure(encoding='utf-8')

OPS = """MOVE LOADI LOADF LOADK LOADKX LOADFALSE LFALSESKIP LOADTRUE LOADNIL GETUPVAL
SETUPVAL GETTABUP GETTABLE GETI GETFIELD SETTABUP SETTABLE SETI SETFIELD NEWTABLE
SELF ADDI ADD SUB MUL MOD POW DIV IDIV BAND BOR BXOR SHL SHR UNM BNOT NOT
LEN CONCAT CLOSE TBC JMP EQ LT LE EQK EQI LTI LEI GTI GEI TEST TESTSET CALL
TAILCALL RETURN RETURN0 RETURN1 FORLOOP FORPREP TFORPREP TFORCALL TFORLOOP SETLIST
CLOSURE VARARG VARARGPREP EXTRAARG""".split()

ABX = {'LOADI', 'LOADF', 'LOADK', 'LOADKX', 'FORLOOP', 'FORPREP', 'TFORPREP', 'CLOSURE'}
OTHER = {'LOADFALSE', 'LFALSESKIP', 'LOADTRUE', 'LOADNIL', 'GETUPVAL', 'SETUPVAL',
         'CLOSE', 'TBC', 'RETURN0', 'RETURN1', 'VARARG', 'VARARGPREP', 'EXTRAARG',
         'TFORCALL', 'TFORLOOP', 'SETLIST'}


def dec(i):
    opi = i & 0x7f
    op = OPS[opi] if opi < len(OPS) else '?%d' % opi
    A = (i >> 7) & 0xff
    k = (i >> 15) & 1
    B = (i >> 16) & 0xff
    C = (i >> 24) & 0xff
    Bx = (i >> 15) & 0x1ffff
    sJ = ((i >> 7) & 0x1ffffff) - 16777215
    return op, A, k, B, C, Bx, sJ


class R:
    def __init__(self, d):
        self.d = d
        self.p = 0

    def u8(self):
        v = self.d[self.p]
        self.p += 1
        return v

    def u32(self):
        v = struct.unpack_from('<I', self.d, self.p)[0]
        self.p += 4
        return v

    def u64(self):
        v = struct.unpack_from('<Q', self.d, self.p)[0]
        self.p += 8
        return v

    def blob(self, n):
        v = self.d[self.p:self.p + n]
        self.p += n
        return v

    def string(self):
        n = self.u8()
        if n == 0xff:
            return None
        if n & 0x80:
            n = (n & 0x7f) | (self.u8() << 7)
        if n == 0:
            return b''
        return self.blob(n)


def load(fn):
    d = open(fn, 'rb').read()
    r = R(d)
    assert d[:4] == b'\x1bLua'
    r.p = 4
    r.u8(); r.u8(); r.u64(); r.u8(); r.u8(); r.u8(); r.u64(); r.u64()
    out = {}
    cnt = [0]

    def proto(depth):
        idx = cnt[0]
        cnt[0] += 1
        r.string()                  # source
        r.u8()                      # linedefined gap byte? (keep original layout)
        linedefined = r.u32()
        lastlinedefined = r.u32()
        numparams = r.u8()
        is_vararg = r.u8()
        maxstack = r.u8()
        ncode = r.u32()
        code = [r.u32() for _ in range(ncode)]
        nk = r.u32()
        ks = []
        for _ in range(nk):
            t = r.u8()
            if t == 0:
                ks.append(None)
            elif t == 1:
                ks.append(bool(r.u8()))
            elif t == 3:
                ks.append(struct.unpack('<d', r.blob(8))[0])
            elif t == 0x13:
                ks.append(struct.unpack('<q', r.blob(8))[0])
            elif t == 4:
                ks.append(r.string())
            else:
                raise ValueError('const tag %d' % t)
        nup = r.u32()
        ups = [(r.u8(), r.u8(), r.u8()) for _ in range(nup)]
        npr = r.u32()
        kids = [proto(depth + 1)['idx'] for _ in range(npr)]
        out[idx] = dict(idx=idx, params=numparams, vararg=is_vararg, stack=maxstack,
                        line=linedefined, consts=ks, upvals=ups, code=code, children=kids)
        return out[idx]

    proto(0)
    return out


if __name__ == '__main__':
    P = load(sys.argv[1] if len(sys.argv) > 1 else r'.tmp/relay.luac')
    for i in sorted(P):
        pr = P[i]
        print('\n=== proto %d params=%d vararg=%d stack=%d children=%s'
              % (i, pr['params'], pr['vararg'], pr['stack'], pr['children']))
        cs = pr['consts']
        print('    consts:', {n: (v if isinstance(v, (str, bytes)) else v)
                              for n, v in enumerate(cs)})
        print('    upvals:', pr['upvals'])
        for pc, ins in enumerate(pr['code']):
            op, A, k, B, C, Bx, sJ = dec(ins)
            if op in ABX:
                extra = 'A=%d Bx=%d' % (A, Bx)
                if op == 'LOADK' and Bx < len(cs):
                    extra += '  ; %r' % (cs[Bx],)
            elif op == 'JMP':
                extra = 'sJ=%d -> %d' % (sJ, pc + 1 + sJ)
            elif op in OTHER:
                extra = 'A=%d' % A
            else:
                extra = 'A=%d B=%d C=%d%s' % (A, B, C, ' k' if k else '')
                for nm, v in (('B', B), ('C', C)):
                    if op in ('GETTABUP', 'GETFIELD', 'SETFIELD', 'SETTABUP', 'SELF',
                              'GETTABLE', 'SETTABLE', 'EQK') and v < len(cs) \
                       and isinstance(cs[v], bytes):
                        extra += '  [%s=%r]' % (nm, cs[v])
            print('  [%3d] %08X  %-12s %s' % (pc, ins, op, extra))
