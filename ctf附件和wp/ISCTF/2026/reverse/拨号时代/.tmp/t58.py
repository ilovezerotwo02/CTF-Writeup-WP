import struct
import zipfile

apk = zipfile.ZipFile('../拨号时代.apk')
so = apk.read('lib/arm64-v8a/libdial.so')

TEXT_OFF, TEXT_ADDR, TEXT_SIZE = 0x10404, 0x14404, 0x30414

TARGETS = {
    0x4dad: 'session.key[1]', 0x5bd9: 'session.key[0]', 0x6604: 'session.mask',
    0x5be8: 'channel.hkdf', 0x60d6: 'D6-KEYTAB v3', 0x635d: 'relay.slot',
    0x67b2: 'envelope.sealed', 0x5478: 'envelope.pending', 0x4c8b: 'legacy.mode=off',
    0x60be: 'legacy interface failed', 0x5516: 'bridge unavailable', 0x6352: 'host error',
    0x6f0d: 'D6SE1-blob', 0x45e0: 'substrat', 0x4618: 'patchCon', 0x466f: 'open_rec',
}


def sx(v, bits):
    return v - (1 << bits) if v >> (bits - 1) else v


def rd32(off):
    return struct.unpack_from('<I', so, off)[0]


hits = []
page = {}
for i in range(0, TEXT_SIZE, 4):
    w = rd32(TEXT_OFF + i)
    a = TEXT_ADDR + i
    # ADRP
    if (w & 0x9F000000) == 0x90000000:
        rd = w & 0x1F
        immlo = (w >> 29) & 0x3
        immhi = (w >> 5) & 0x7FFFF
        imm = sx((immhi << 2) | immlo, 21) << 12
        page[rd] = (a & ~0xFFF) + imm
    # ADD (immediate, shift 0) / LDR (unsigned offset) 64-bit
    elif (w & 0xFF800000) == 0x91000000:
        rd = w & 0x1F
        rn = (w >> 5) & 0x1F
        imm = (w >> 10) & 0xFFF
        if rn in page:
            t = page[rn] + imm
            if t in TARGETS:
                hits.append((a, 'add', TARGETS[t], t))
    elif (w & 0xFFC00000) == 0xF9400000:
        rd = w & 0x1F
        rn = (w >> 5) & 0x1F
        imm = ((w >> 10) & 0xFFF) * 8
        if rn in page:
            t = page[rn] + imm
            if t in TARGETS:
                hits.append((a, 'ldr', TARGETS[t], t))
    elif (w & 0x7C000000) == 0x14000000 or (w & 0xFC000000) == 0x94000000:
        if (w & 0x7C000000) == 0x14000000:
            pass
    if (w & 0xFFFFFFFF) in (0xD65F03C0,):
        pass

for a, kind, name, t in hits:
    print('%#08x %-4s %-28s %#08x' % (a, kind, name, t))
print('total', len(hits))
