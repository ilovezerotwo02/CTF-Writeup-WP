"""Lua 5.4 luac 精确反汇编器（按官方 lopcodes 表解码 A/B/C/k/Bx/sBx/sJ）。

用法: python .tmp\luadis3.py .tmp\relay.luac > .tmp\relay_full3.txt
"""
import sys

M32 = 0xFFFFFFFF


def iABC(i):
    return ((i >> 7) & 0xFF, (i >> 16) & 0xFF, (i >> 24) & 0xFF)


def iABx(i):
    return ((i >> 7) & 0xFF, (i >> 15) & 0x1FFFF)


def iAsBx(i):
    return ((i >> 7) & 0xFF, ((i >> 15) & 0x1FFFF) - 65535)


def iAx(i):
    return (i >> 7) & 0x3FFFFFF


def isJ(i):
    return (i >> 7) & 0x1FFFFFF


def isK(i):
    return (i >> 15) & 1


# name -> (mode, fields)  mode: 'ABC' | 'ABx' | 'AsBx' | 'Ax' | 'sJ'
OPS = [
    ('MOVE', 'ABC'), ('LOADI', 'AsBx'), ('LOADF', 'AsBx'), ('LOADK', 'ABx'),
    ('LOADKX', 'ABx'), ('LOADFALSE', 'ABC'), ('LFALSESKIP', 'ABC'), ('LOADTRUE', 'ABC'),
    ('LOADNIL', 'ABC'), ('GETUPVAL', 'ABC'), ('SETUPVAL', 'ABC'), ('GETTABUP', 'ABC'),
    ('GETTABLE', 'ABC'), ('GETI', 'ABC'), ('GETFIELD', 'ABC'), ('SETTABUP', 'ABC'),
    ('SETTABLE', 'ABC'), ('SETI', 'ABC'), ('SETFIELD', 'ABC'), ('NEWTABLE', 'ABC'),
    ('SELF', 'ABC'), ('ADDI', 'ABC'), ('ADDK', 'ABC'), ('SUBK', 'ABC'),
    ('MULK', 'ABC'), ('MODK', 'ABC'), ('POWK', 'ABC'), ('DIVK', 'ABC'),
    ('IDIVK', 'ABC'), ('BANDK', 'ABC'), ('BORK', 'ABC'), ('BXORK', 'ABC'),
    ('SHRI', 'ABC'), ('SHLI', 'ABC'), ('ADD', 'ABC'), ('SUB', 'ABC'),
    ('MUL', 'ABC'), ('MOD', 'ABC'), ('POW', 'ABC'), ('DIV', 'ABC'),
    ('IDIV', 'ABC'), ('BAND', 'ABC'), ('BOR', 'ABC'), ('BXOR', 'ABC'),
    ('SHL', 'ABC'), ('SHR', 'ABC'), ('MMBIN', 'ABC'), ('MMBINI', 'ABC'),
    ('MMBINK', 'ABC'), ('UNM', 'ABC'), ('BNOT', 'ABC'), ('NOT', 'ABC'),
    ('LEN', 'ABC'), ('CONCAT', 'ABC'), ('CLOSE', 'ABC'), ('TBC', 'ABC'),
    ('JMP', 'sJ'), ('EQ', 'ABC'), ('LT', 'ABC'), ('LE', 'ABC'),
    ('EQK', 'ABC'), ('EQI', 'ABC'), ('LTI', 'ABC'), ('LEI', 'ABC'),
    ('GTI', 'ABC'), ('GEI', 'ABC'), ('TEST', 'ABC'), ('TESTSET', 'ABC'),
    ('CALL', 'ABC'), ('TAILCALL', 'ABC'), ('RETURN', 'ABC'), ('RETURN0', 'ABC'),
    ('RETURN1', 'ABC'), ('FORLOOP', 'ABx'), ('FORPREP', 'ABx'), ('TFORPREP', 'ABx'),
    ('TFORCALL', 'ABC'), ('TFORLOOP', 'ABx'), ('SETLIST', 'ABC'), ('CLOSURE', 'ABx'),
    ('VARARG', 'ABC'), ('VARARGPREP', 'ABC'), ('EXTRAARG', 'Ax'),
]

MAX_OP = 0x52


class R:
    def __init__(self, b, p=0):
        self.b = b
        self.p = p

    def u8(self):
        v = self.b[self.p]
        self.p += 1
        return v

    def u32(self):
        v = int.from_bytes(self.b[self.p:self.p + 4], 'little')
        self.p += 4
        return v

    def i64(self):
        v = int.from_bytes(self.b[self.p:self.p + 8], 'little')
        self.p += 8
        return v

    def i32(self):
        return self.u32()

    def u64(self):
        return int.from_bytes(self.b[self.p:self.p + 8], 'little')

    def blob(self, n):
        v = self.b[self.p:self.p + n]
        self.p += n
        return v


def getstr(p, size_t_is_u64=True):
    """Lua 5.4 dump: size_t for strings. luac from 5.4.0-5.4.4 uses 8-byte size_t."""
    n = p.u64() if size_t_is_u64 else p.u32()
    if n == 0:
        return None
    return p.blob(n - 1).decode('utf-8', 'replace')


def size(p, n):
    return p.u64() if n == 8 else p.u32()


def load_proto(p, sizet):
    out = {}
    out['source'] = getstr(p, sizet == 8)
    out['linedefined'] = p.u32()
    out['lastlinedefined'] = p.u32()
    out['numparams'] = p.u8()
    out['is_vararg'] = p.u8()
    out['maxstacksize'] = p.u8()
    code = []
    n = p.u32()
    for _ in range(n):
        code.append(p.u32())
    out['code'] = code
    k = []
    nk = p.u32()
    for _ in range(nk):
        t = p.u8()
        if t == 0:
            k.append(('nil', None))
        elif t == 1:
            k.append(('bool', p.u8() != 0))
        elif t == 3:
            k.append(('int', p.i64()))
        elif t == 19:
            k.append(('float', p.i64()))
        elif t == 20:
            k.append(('str', getstr(p, sizet == 8)))
        else:
            raise ValueError('bad const tag %d at %d' % (t, p.p))
    out['k'] = k
    np = p.u32()
    out['protos'] = [load_proto(p, sizet) for _ in range(np)]
    nu = p.u32()
    out['upvals'] = [(p.u8(), p.u8(), p.u8()) for _ in range(nu)]
    out['debug'] = (p.u32(), p.u32(), p.u32())
    return out


def load(data):
    for sizet in (8, 4):
        try:
            p = R(data, 0)
            p.blob(4)               # \x1bLua
            ver = p.u8()
            fmt = p.u8()
            p.blob(6)               # LUAC_DATA
            p.u8()                  # sizeof(Instruction)
            p.u8()                  # sizeof(lua_Integer)
            p.u8()                  # sizeof(lua_Number)
            p.i64()                 # LUAC_INT
            p.i64()                 # LUAC_NUM
            n = p.u8()
            main = load_proto(p, sizet)
            return dict(ver=ver, fmt=fmt, nup=n, main=main)
        except Exception:
            continue
    raise SystemExit('parse failed')


def kstr(proto, idx):
    k = proto['k']
    if idx >= len(k):
        return '<K%d>' % idx
    t, v = k[idx]
    return repr(v) if t == 'str' else '%s:%r' % (t, v)


def dump(proto, name, idx, out, depth=0):
    out.append('%s; proto %s  params=%d vararg=%d stack=%d lines %d..%d'
               % ('  ' * depth, name, proto['numparams'], proto['is_vararg'],
                  proto['maxstacksize'], proto['linedefined'], proto['lastlinedefined']))
    ks = ', '.join('%d:%s' % (i, kstr(proto, i)) for i in range(len(proto['k'])))
    out.append('%s; consts: %s' % ('  ' * depth, ks))
    out.append('%s; upvals: %s' % ('  ' * depth, proto['upvals']))
    for pc, ins in enumerate(proto['code']):
        op = ins & 0x7F
        if op > MAX_OP:
            out.append('%s  [%3d] %08X  <bad op %d>' % ('  ' * depth, pc, ins, op))
            continue
        nm, mode = OPS[op]
        if mode == 'ABC':
            a, b, c = iABC(ins)
            k = isK(ins)
            cs = ('K[%d]=%s' % (c, kstr(proto, c))) if k else ('R%d' % c)
            out.append('%s  [%3d] %08X  %-12s A=%d B=%d C=%d%s'
                       % ('  ' * depth, pc, ins, nm, a, b, c, ('  ; ' + cs) if k else ''))
        elif mode == 'ABx':
            a, bx = iABx(ins)
            out.append('%s  [%3d] %08X  %-12s A=%d Bx=%d' % ('  ' * depth, pc, ins, nm, a, bx))
        elif mode == 'AsBx':
            a, sb = iAsBx(ins)
            out.append('%s  [%3d] %08X  %-12s A=%d sBx=%d' % ('  ' * depth, pc, ins, nm, a, sb))
        elif mode == 'Ax':
            out.append('%s  [%3d] %08X  %-12s Ax=%d' % ('  ' * depth, pc, ins, nm, iAx(ins)))
        else:
            j = isJ(ins)
            out.append('%s  [%3d] %08X  %-12s sJ=%d -> %d'
                       % ('  ' * depth, pc, ins, nm, j, pc + 1 + j))
    for i, ch in enumerate(proto['protos']):
        dump(ch, 'child%d_of_%s' % (i, name), i, out, depth + 1)


def main():
    path = sys.argv[1]
    data = open(path, 'rb').read()
    d = load(data)
    out = ['; version=%d format=%d nup=%d' % (d['ver'], d['fmt'], d['nup'])]
    dump(d['main'], 'main', 0, out)
    sys.stdout.write('\n'.join(out) + '\n')


if __name__ == '__main__':
    main()
