import struct, sys, os

def build_elf(code, base=0x100000):
    """Build a minimal ET_EXEC ELF64 AArch64 with one PT_LOAD containing code."""
    ehsize = 64
    phoff = 64
    phentsize = 56
    phnum = 1
    off = ehsize + phentsize * phnum
    # align code to 8
    hdr = bytearray()
    # e_ident
    hdr += b'\x7fELF' + bytes([2, 1, 1, 0]) + bytes(8)
    hdr += struct.pack('<HHI', 2, 0xB7, 1)          # type=EXEC, machine=AArch64, version
    hdr += struct.pack('<Q', base + off)             # e_entry
    hdr += struct.pack('<Q', phoff)
    hdr += struct.pack('<Q', 0)                      # e_shoff
    hdr += struct.pack('<I', 0)                      # e_flags
    hdr += struct.pack('<H', ehsize)
    hdr += struct.pack('<H', phentsize)
    hdr += struct.pack('<H', phnum)
    hdr += struct.pack('<H', 64)                     # e_shentsize
    hdr += struct.pack('<H', 0)                      # e_shnum
    hdr += struct.pack('<H', 0)                      # e_shstrndx
    assert len(hdr) == 64, len(hdr)
    ph = struct.pack('<IIQQQQQQ', 1, 5, 0, base, base, off + len(code), off + len(code), 0x10000)
    assert len(ph) == 56
    return bytes(hdr) + ph + code


if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    base = int(sys.argv[3], 16) if len(sys.argv) > 3 else 0x100000
    code = open(src, 'rb').read()
    open(dst, 'wb').write(build_elf(code, base))
    print('wrote', dst, len(code), 'bytes, entry %#x' % (base + 120))
