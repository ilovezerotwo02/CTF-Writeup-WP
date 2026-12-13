"""Hand transcription of dsp_handler.bin opcodes 0x93 / 0xc7 (keytab encoders)."""
M = 0xffffffff


def ror32(x, a):
    a &= 31
    x &= M
    if a == 0:
        return x
    return ((x >> a) | (x << (32 - a))) & M


def lsr32(x, a):
    a &= 31
    return (x & M) >> a


def lsl32(x, a):
    a &= 31
    return ((x & M) << a) & M


def rev16(x):
    b = (x & M).to_bytes(4, 'little')
    return int.from_bytes(bytes([b[1], b[0], b[3], b[2]]), 'little')


def _tail(w8, w9):
    """0x1010974..0x101098c: build the 8-byte encoded record."""
    if (w8 & 1) == 0:
        v = w9 & M
    else:
        v = rev16(w9)
    out = bytearray(8)
    out[0] = ((w8 & 1) << 2) & 0xff
    out[1] = 8
    out[2] = 0
    out[3] = 0x41
    out[4] = v & 0xff
    out[5] = (v >> 8) & 0xff
    out[6] = 0
    out[7] = 0
    return bytes(out)


def op_c7(stim0, stim1):
    """0x10108e8: stateless encoder (no 16-byte state involved)."""
    w8 = stim0 & M
    w10 = stim1 & M
    x9 = w8 * 0x24924925
    w9 = (x9 >> 32) & M
    w12v = (w8 - w9) & M
    w9 = (w9 + (w12v >> 1)) & M
    w9 = w9 >> 2
    w10 = (w10 * 0x9e37) & M
    w10 = (w8 * 0x6d2b + w10) & M
    w9 = (w9 - ((w9 << 3) & M)) & M
    w9 = (w8 + w9) & M
    w10 = (w10 + 0x1f3d) & M
    w11 = (w9 + 1) & M
    w12v = w10 & 0xffff
    w9 = w9 ^ 0xf
    w10 = lsl32(w10, w11)
    w9 = (w12v >> (w9 & 31)) & M
    w10 = w10 & 0xfffe
    w9 = (w10 | w9) & M
    w9 = w9 ^ 0x0a73d
    return _tail(w8, w9), w9


def op_c7_cap(stim0, alow):
    """cap given stim0 and A&0xffff only (A = (stim1*0x9e37 + stim0*0x6d2b + 0x1f3d))."""
    w8 = stim0 & M
    w10 = alow & M
    w11 = 0  # unused here
    # replicate: A form directly
    w9 = ((w8 * 0x24924925) >> 32) & M
    w12v = (w8 - w9) & M
    w9 = (w9 + (w12v >> 1)) & M
    w9 = w9 >> 2
    w9 = (w9 - ((w9 << 3) & M)) & M
    w9 = (w8 + w9) & M
    w11 = (w9 + 1) & M
    w12v = w10 & 0xffff
    w9 = w9 ^ 0xf
    w1016 = lsl32(w10, w11)
    w9 = (w12v >> (w9 & 31)) & M
    w1016 = w1016 & 0xfffe
    w9 = (w1016 | w9) & M
    w9 = w9 ^ 0x0a73d
    if (w8 & 1) == 0:
        v = w9
    else:
        v = rev16(w9)
    return (v >> 8) & 0xff, v & 0xff


def op_93(st, stim0, stim1):
    """0x101049c: stateful sampler. st = list of 4 u32 (in/out)."""
    w8 = stim0 & M
    w9 = stim1 & M
    w11 = 0x08421085
    w18 = 0xf0f0f0f1
    w10 = (w8 + (w8 << 1)) & M
    w16 = (w8 << 3) & M
    w13 = (w10 + 5) & M
    w16 = (w16 - w8) & M
    x10 = w13 * w11
    w15 = st[0] & M
    w11b = st[1] & M
    x18 = w16 * w18
    w14 = (x10 >> 32) & M
    w12 = st[2] & M
    w10b = st[3] & M
    w17 = (w13 - w14) & M
    w0 = (w9 ^ ((w15 << 11) & M)) & M
    w18 = (x18 >> 36) & M
    w14 = (w14 + (w17 >> 1)) & M
    w17c = 0x24924925
    w15 = (w0 ^ w15) & M
    w0b = (w11b ^ w10b) & M
    w13 = (w13 + (w14 >> 4)) & M
    w14b = w10b >> 19
    x17 = w8 * w17c
    w9 = (w9 ^ w12) & M
    # stp w11b,w12,[x1]  -> st[0]=w11b, st[1]=w12
    w11 = 0x0a73d
    w14 = w14b ^ (w15 >> 8)
    w13 = (~w13) & M
    w15 = (w10b ^ w15) & M
    w13 = ror32(w0b, w13)
    w17 = (x17 >> 32) & M
    w14 = (w14 ^ w15) & M
    w15 = (w18 + ((w18 << 4) & M)) & M
    w13 = (w13 ^ ror32(w14, 25)) & M
    w18n = (w8 - w17) & M
    newst = w14
    w17 = (w17 + (w18n >> 1)) & M
    w15 = (w16 - w15) & M
    w9 = (w13 ^ w9) & M
    w9 = lsr32(w9, w15)
    w15 = w17 >> 2
    w9 = (w9 * 0x9e37) & M
    w15 = (w15 - ((w15 << 3) & M)) & M
    w9 = (w8 * 0x6d2b + w9) & M
    w15 = (w8 + w15) & M
    w9 = (w9 + 0x1f3d) & M
    w13 = (w15 + 1) & M
    w15 = w15 ^ 0xf
    w13 = lsl32(w9, w13)
    w9 = w9 & 0xffff
    w9 = (w9 >> (w15 & 31)) & M
    w12 = w13 & 0xfffe
    w9 = (w12 | w9) & M
    w9 = w9 ^ w11
    st[0] = w11b
    st[1] = w12
    st[2] = w10b
    st[3] = newst
    return _tail(w8, w9), w9
