import struct

OPS = """MOVE LOADI LOADF LOADK LOADKX LOADFALSE LFALSESKIP LOADTRUE LOADNIL GETUPVAL
SETUPVAL GETTABUP GETTABLE GETI GETFIELD SETTABUP SETTABLE SETI SETFIELD NEWTABLE SELF
ADDI ADDK SUBK MULK MODK POWK DIVK IDIVK BANDK BORK BXORK SHRI SHLI
ADD SUB MUL MOD POW DIV IDIV BAND BOR BXOR SHL SHR MMBIN MMBINI MMBINK
UNM BNOT NOT LEN CONCAT CLOSE TBC JMP EQ LT LE EQK EQI LTI LEI GTI GEI
TEST TESTSET CALL TAILCALL RETURN RETURN0 RETURN1 FORLOOP FORPREP TFORPREP TFORCALL
TFORLOOP SETLIST CLOSURE VARARG VARARGPREP EXTRAARG""".split()

# opcode -> mode: (A,B,C) or (A,Bx) or (A,sBx) or (A,sJ) or (A,)
MODE = {}
for i, n in enumerate(OPS):
    MODE[n] = 'ABC'
for n in ('LOADK', 'LOADKX', 'GETTABUP', 'SETTABUP', 'NEWTABLE', 'SETLIST', 'CLOSURE', 'MMBINK', 'EQK'):
    MODE[n] = 'ABx' if n in ('LOADK', 'LOADKX', 'CLOSURE', 'MMBINK') else 'ABC'
for n in ('JMP',):
    MODE[n] = 'sJ'
for n in ('LOADI', 'LOADF', 'GETUPVAL', 'SETUPVAL', 'GETTABLE', 'GETI', 'GETFIELD', 'SETTABLE',
          'SETI', 'SETFIELD', 'SELF', 'ADDI', 'ADDK', 'SUBK', 'MULK', 'MODK', 'POWK', 'DIVK',
          'IDIVK', 'BANDK', 'BORK', 'BXORK', 'SHRI', 'SHLI', 'ADD', 'SUB', 'MUL', 'MOD', 'POW',
          'DIV', 'IDIV', 'BAND', 'BOR', 'BXOR', 'SHL', 'SHR', 'MMBIN', 'MMBINI', 'EQ', 'LT',
          'LE', 'EQI', 'LTI', 'LEI', 'GTI', 'GEI', 'TEST', 'TESTSET', 'CALL', 'TAILCALL',
          'RETURN', 'FORLOOP', 'FORPREP', 'TFORPREP', 'TFORCALL', 'TFORLOOP', 'VARARG',
          'VARARGPREP', 'UNM', 'BNOT', 'NOT', 'LEN', 'CONCAT', 'CLOSE', 'TBC', 'RETURN0',
          'RETURN1'):
    MODE[n] = 'ABC' if n not in ('LOADI', 'VARARGPREP', 'VARARG', 'RETURN0', 'RETURN1') else 'ASBX'


class R:
    def __init__(self, b):
        self.b = b
        self.p = 0

    def byte(self):
        v = self.b[self.p]
        self.p += 1
        return v

    def size(self):
        x = 0
        while True:
            c = self.byte()
            x = (x << 7) | (c & 0x7f)
            if c & 0x80:
                return x

    def integer(self):
        return struct.unpack('<q', self.b[self.p:self.p + 8])[0] if False else self._int()

    def _int(self):
        x = self.size()
        # signed via zigzag? Lua dumps signed ints as size_t cast
        return x - (1 << 64) if x >> 63 else x

    def num(self):
        v = struct.unpack_from('<d', self.b, self.p)[0]
        self.p += 8
        return v

    def string(self):
        n = self.size()
        if n == 0:
            return None
        s = self.b[self.p:self.p + n - 1]
        self.p += n - 1
        return s


def load_proto(r, psource, depth=0):
    f = {}
    src = r.string()
    f['source'] = src if src is not None else psource
    f['linedefined'] = r.size()
    f['lastlinedefined'] = r.size()
    f['numparams'] = r.byte()
    f['is_vararg'] = r.byte()
    f['maxstacksize'] = r.byte()
    n = r.size()
    f['code'] = [struct.unpack_from('<I', r.b, r.p + 4 * i)[0] for i in range(n)]
    r.p += 4 * n
    n = r.size()
    ks = []
    for _ in range(n):
        t = r.byte()
        if t == 0:
            ks.append(('nil', None))
        elif t == 1:
            ks.append(('bool', False))
        elif t == 17:
            ks.append(('bool', True))
        elif t == 3:
            ks.append(('int', r._int()))
        elif t == 19:
            ks.append(('flt', r.num()))
        elif t == 4:
            ks.append(('str', r.string().decode('utf-8', 'replace')))
        elif t == 20:
            ks.append(('lstr', r.string().decode('utf-8', 'replace')))
        else:
            raise ValueError('const tag %d at %d' % (t, r.p))
    f['k'] = ks
    n = r.size()
    ups = []
    for _ in range(n):
        ups.append((r.byte(), r.byte(), r.byte()))
    f['upvals'] = ups
    n = r.size()
    f['protos'] = [load_proto(r, f['source'], depth + 1) for _ in range(n)]
    nl = r.size()
    f['lines'] = [r.byte() for _ in range(nl)]
    na = r.size()
    f['absline'] = [(r.size(), r.size()) for _ in range(na)]
    nv = r.size()
    lv = []
    for _ in range(nv):
        nm = r.string()
        lv.append((nm.decode('utf-8', 'replace') if nm else None, r.size(), r.size()))
    f['locvars'] = lv
    nu = r.size()
    uv = []
    for _ in range(nu):
        nm = r.string()
        uv.append(nm.decode('utf-8', 'replace') if nm else None)
    f['upnames'] = uv
    return f


def undump(data):
    r = R(data)
    assert data[:4] == b'\x1bLua', data[:4]
    r.p = 12
    isz, tsz, nsz = data[12], data[13], data[14]
    assert (isz, tsz, nsz) == (4, 8, 8), (isz, tsz, nsz)
    r.p = 15
    assert struct.unpack_from('<q', data, 15)[0] == 0x5678
    r.p = 23
    assert abs(struct.unpack_from('<d', data, 23)[0] - 370.5) < 1e-9
    r.p = 31
    nup = r.byte()
    main = load_proto(r, None)
    main['nup'] = nup
    main['consumed'] = r.p
    return main


def dis(f, name, out):
    out.append('=== %s params=%d vararg=%d stack=%d lines %d..%d code=%d consts=%d protos=%d ===' %
               (name, f['numparams'], f['is_vararg'], f['maxstacksize'], f['linedefined'],
                f['lastlinedefined'], len(f['code']), len(f['k']), len(f['protos'])))
    for i, k in enumerate(f['k']):
        out.append('  K[%d] = %s %r' % (i, k[0], k[1]))
    for i, (inst, ln) in enumerate(zip(f['code'], f['lines'] or [0] * len(f['code']))):
        op = inst & 0x7f
        A = (inst >> 7) & 0xff
        k = (inst >> 15) & 1
        B = (inst >> 16) & 0xff
        C = (inst >> 24) & 0xff
        Bx = (inst >> 15) & 0x1ffff
        sBx = Bx - 0xffff
        sJ = ((inst >> 7) & 0x1ffffff) - 0xffffff
        Ic = (inst >> 7) & 0xffffff
        nm = OPS[op] if op < len(OPS) else 'OP_%d' % op
        if nm in ('LOADK', 'LOADKX', 'CLOSURE', 'MMBINK'):
            out.append('  %3d L%-4d %-10s A=%d Bx=%d' % (i, ln, nm, A, Bx))
        elif nm == 'JMP':
            out.append('  %3d L%-4d %-10s -> %d' % (i, ln, nm, i + 1 + sJ))
        elif nm in ('LOADI',):
            out.append('  %3d L%-4d %-10s A=%d sBx=%d' % (i, ln, nm, A, sBx))
        elif nm in ('EQ', 'LT', 'LE', 'EQI', 'LTI', 'LEI', 'GTI', 'GEI', 'TEST', 'TESTSET'):
            out.append('  %3d L%-4d %-10s A=%d B=%d k=%d' % (i, ln, nm, A, B, k))
        elif nm in ('CALL', 'TAILCALL', 'RETURN', 'FORLOOP', 'FORPREP', 'TFORLOOP',
                    'SETLIST', 'VARARG', 'GETTABUP', 'SETTABUP', 'SELF', 'NEWTABLE',
                    'CONCAT', 'TFORCALL', 'ADDI'):
            out.append('  %3d L%-4d %-10s A=%d B=%d C=%d' % (i, ln, nm, A, B, C))
        else:
            out.append('  %3d L%-4d %-10s A=%d B=%d C=%d' % (i, ln, nm, A, B, C))
    for j, p in enumerate(f['protos']):
        dis(p, '%s/%d' % (name, j), out)


if __name__ == '__main__':
    d = open('relay.lua', 'rb').read()
    m = undump(d)
    print('consumed %d / %d  nup=%d upnames=%s' % (m['consumed'], len(d), m['nup'], m['upnames']))
    out = []
    dis(m, 'main', out)
    txt = '\n'.join(out)
    open('relay_dis.txt', 'w', encoding='utf-8').write(txt)
    print(txt[:4000])
