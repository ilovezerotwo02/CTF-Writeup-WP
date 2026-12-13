"""Lua 5.4 bytecode 反汇编器（纯标准库，无需 lua 可执行文件）。"""
import sys

OPS = """MOVE LOADI LOADF LOADK LOADKX LOADFALSE LFALSESKIP LOADTRUE LOADNIL GETUPVAL
SETUPVAL GETTABUP GETTABLE GETI GETFIELD SETTABUP SETTABLE SETI SETFIELD NEWTABLE SELF
ADDI ADDK SUBK MULK MODK POWK DIVK IDIVK BANDK BORK BXORK SHRI SHLI ADD SUB MUL MOD POW
DIV IDIV BAND BOR BXOR SHL SHR MMBIN MMBINI MMBINK UNM BNOT NOT LEN CONCAT CLOSE TBC JMP
EQ LT LE EQK EQI LTI LEI GTI GEI TEST TESTSET CALL TAILCALL RETURN RETURN0 RETURN1
FORLOOP FORPREP TFORPREP TFORCALL TFORLOOP SETLIST CLOSURE VARARG VARARGPREP EXTRAARG""".split()
OPMAP = {i: n for i, n in enumerate(OPS)}
iABC = {'MOVE','LOADI','LOADF','LOADK','LOADKX','LOADFALSE','LFALSESKIP','LOADTRUE','LOADNIL',
        'GETUPVAL','SETUPVAL','GETTABUP','GETTABLE','GETI','GETFIELD','SETTABUP','SETTABLE',
        'SETI','SETFIELD','NEWTABLE','SELF','ADDI','ADDK','SUBK','MULK','MODK','POWK','DIVK',
        'IDIVK','BANDK','BORK','BXORK','SHRI','SHLI','ADD','SUB','MUL','MOD','POW','DIV','IDIV',
        'BAND','BOR','BXOR','SHL','SHR','MMBIN','MMBINI','MMBINK','UNM','BNOT','NOT','LEN',
        'CONCAT','CLOSE','TBC','JMP','EQ','LT','LE','EQK','EQI','LTI','LEI','GTI','GEI','TEST',
        'TESTSET','CALL','TAILCALL','RETURN','RETURN0','RETURN1','FORLOOP','FORPREP','TFORPREP',
        'TFORCALL','TFORLOOP','SETLIST','CLOSURE','VARARG','VARARGPREP','EXTRAARG'}
iABx = {'LOADKX','CLOSURE'}
iAsBx = {'JMP','FORLOOP','FORPREP','TFORPREP','TFORLOOP'}
isJ = {'JMP','FORLOOP','FORPREP','TFORPREP','TFORLOOP'}

# 位域：op 7, A 8, k 1, B 8, C 8 ; Bx 17, sBx 17, sJ 25
def decode(i):
    op = i & 0x7F
    A = (i >> 7) & 0xFF
    k = (i >> 15) & 1
    B = (i >> 16) & 0xFF
    C = (i >> 24) & 0xFF
    Bx = (i >> 15) & 0x1FFFF
    sBx = Bx - 65535
    sJ = (i >> 7) & 0x1FFFFFF
    if sJ & 0x1000000:
        sJ -= 0x2000000
    return op, A, B, C, k, Bx, sBx, sJ


class R:
    def __init__(self, b):
        self.b = b
        self.p = 0

    def u8(self):
        v = self.b[self.p]; self.p += 1; return v

    def varint(self):
        # Lua 5.4 dumpSize/dumpInt 用变长 7 位编码，末字节最高位为 1
        x = 0
        shift = 0
        while True:
            c = self.b[self.p]; self.p += 1
            x |= (c & 0x7F) << shift
            if c & 0x80:
                break
            shift += 7
        return x

    def string(self):
        n = self.varint()
        if n == 0:
            return None
        n -= 1
        s = self.b[self.p:self.p + n]; self.p += n
        return s


def parse_function(r, depth=0):
    fn = {}
    fn['source'] = r.string()
    fn['linedefined'] = r.varint()
    fn['lastlinedefined'] = r.varint()
    fn['numparams'] = r.u8()
    fn['is_vararg'] = r.u8()
    fn['maxstacksize'] = r.u8()
    n = r.varint()
    fn['code'] = [int.from_bytes(r.b[r.p + 4 * i:r.p + 4 * i + 4], 'little') for i in range(n)]
    r.p += 4 * n
    n = r.varint()
    consts = []
    for _ in range(n):
        t = r.u8()
        if t == 0:      # nil
            consts.append(('nil', None))
        elif t == 1:    # boolean
            consts.append(('bool', r.u8()))
        elif t == 3:    # integer (LUA_VNUMINT)
            consts.append(('int', int.from_bytes(r.b[r.p:r.p + 8], 'little', signed=True)))
            r.p += 8
        elif t == 19:   # float (LUA_VNUMFLT)
            import struct as _s
            consts.append(('flt', _s.unpack('<d', r.b[r.p:r.p + 8])[0]))
            r.p += 8
        elif t in (4, 20):  # short/long string
            consts.append(('str', r.string()))
        else:
            raise ValueError('const tag %d at %d' % (t, r.p))
    fn['consts'] = consts
    n = r.varint()
    ups = []
    for _ in range(n):
        instack = r.u8(); idx = r.u8(); kind = r.u8()
        ups.append((instack, idx, kind))
    fn['upvals'] = ups
    n = r.varint()
    fn['protos'] = [parse_function(r, depth + 1) for _ in range(n)]
    # debug
    nl = r.varint(); r.p += 4 * nl
    na = r.varint(); r.p += 4 * na
    nloc = r.varint()
    for _ in range(nloc):
        r.string(); r.varint(); r.varint()
    nup = r.varint()
    for _ in range(nup):
        r.string()
    return fn


def fmt_const(c):
    t, v = c
    if t == 'str':
        return '"%s"' % v.decode('utf-8', 'replace')
    if t == 'flt':
        return repr(v)
    return str(v)


def disasm(fn, depth=0, idx=0):
    ind = '  ' * depth
    name = fn['source']
    print('%s; proto %d params=%d vararg=%d stack=%d lines %d..%d' % (
        ind, idx, fn['numparams'], fn['is_vararg'], fn['maxstacksize'],
        fn['linedefined'], fn['lastlinedefined']))
    print('%s; consts: %s' % (ind, ', '.join('%d:%s' % (i, fmt_const(c)) for i, c in enumerate(fn['consts']))))
    if fn['upvals']:
        print('%s; upvals: %s' % (ind, fn['upvals']))
    for pc, ins in enumerate(fn['code']):
        op, A, B, C, k, Bx, sBx, sJ = decode(ins)
        nm = OPMAP.get(op, 'OP%d' % op)
        if nm in iABx:
            arg = 'A=%d Bx=%d' % (A, Bx)
            if nm == 'LOADKX':
                arg = 'A=%d' % A
        elif nm in isJ:
            arg = 'A=%d sJ=%d -> %d' % (A, sJ, pc + 1 + sJ)
        elif nm in ('LOADI', 'LOADF', 'LOADK', 'LOADFALSE', 'LFALSESKIP', 'LOADTRUE',
                    'LOADNIL', 'GETUPVAL', 'SETUPVAL', 'UNM', 'BNOT', 'NOT', 'LEN',
                    'RETURN0', 'RETURN1', 'VARARGPREP', 'EXTRAARG'):
            arg = 'A=%d' % A
        elif nm == 'LOADK':
            arg = 'A=%d Bx=%d' % (A, Bx)
        else:
            arg = 'A=%d B=%d C=%d%s' % (A, B, C, ' k' if k else '')
        print('%s  [%3d] %08X  %-12s %s' % (ind, pc, ins, nm, arg))
        if nm == 'EXTRAARG':
            print('%s         (extra arg = %d)' % (ind, Bx * 0 + ((ins >> 7) & 0x1FFFFFF)))
    for i, sub in enumerate(fn['protos']):
        disasm(sub, depth + 1, i)


def main(path):
    b = open(path, 'rb').read()
    assert b[:4] == b'\x1bLua', b[:4]
    r = R(b)
    r.p = 4
    ver = r.u8(); fmt = r.u8()
    print('; version=%02x format=%d' % (ver, fmt))
    data = b[r.p:r.p + 6]; r.p += 6
    print('; luacdata=%s' % data.hex())
    sz_ins = r.u8(); sz_int = r.u8(); sz_num = r.u8()
    print('; sizes ins=%d int=%d num=%d' % (sz_ins, sz_int, sz_num))
    luac_int = int.from_bytes(b[r.p:r.p + 8], 'little'); r.p += 8
    import struct as _s
    luac_num = _s.unpack('<d', b[r.p:r.p + 8])[0]; r.p += 8
    print('; luac_int=%#x luac_num=%r' % (luac_int, luac_num))
    main_fn = parse_function(r)
    disasm(main_fn)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main(sys.argv[1])
