import struct

fw = open('apk/assets/dsp_handler.bin', 'rb').read()
print('size', len(fw))
e_phoff = struct.unpack('<Q', fw[0x20:0x28])[0]
e_phentsize = struct.unpack('<H', fw[0x36:0x38])[0]
e_phnum = struct.unpack('<H', fw[0x38:0x3a])[0]
print('phoff', e_phoff, 'phentsize', e_phentsize, 'phnum', e_phnum)
for i in range(e_phnum):
    o = e_phoff + i * e_phentsize
    p_type, p_flags, p_offset, p_vaddr, p_paddr, p_filesz, p_memsz, p_align = struct.unpack(
        '<IIQQQQQQ', fw[o:o + 56])
    print('seg%d type=%d flags=%d off=%#x vaddr=%#x filesz=%#x memsz=%#x align=%#x'
          % (i, p_type, p_flags, p_offset, p_vaddr, p_filesz, p_memsz, p_align))
    if p_filesz:
        print('   first bytes:', fw[p_offset:p_offset + 16].hex())
