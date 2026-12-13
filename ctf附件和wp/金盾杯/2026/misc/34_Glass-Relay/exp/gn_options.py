#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pcapng blocks can carry arbitrary options, including comments (code 1) on
SHB/IDB/EPB. Extract every option we can parse."""
import struct
from pathlib import Path

PCAP = Path(r"D:\桌面\jdxab\misc\103_Glass-Relay\work\incident.pcapng")
data = PCAP.read_bytes()

OPT_NAMES = {1: "comment", 2: "shb_hardware", 3: "shb_os", 4: "shb_userappl",
             2 + 0x100: "", 9: "if_name", 8: "if_description",
             0x0BAD: "custom"}

found = []
off, n = 0, len(data)
counts = {}
while off + 8 <= n:
    btype, blen = struct.unpack_from("<II", data, off)
    if blen < 12 or off + blen > n:
        break
    body = data[off + 8:off + blen - 4]
    counts[btype] = counts.get(btype, 0) + 1

    # option area location depends on block type
    ostart = None
    if btype in (0x0A0D0D0A, 1):        # SHB, IDB  -> options at end
        ostart = None                    # walk from start, tricky; do both
        # SHB body: magic(4) major(2) minor(2) section_len(8) then options
        if btype == 0x0A0D0D0A:
            ostart = 16
            # IDB: linktype(2) reserved(2) snaplen(4) then options
    if btype == 1:
        ostart = 8
    if ostart is not None:
        p = ostart
        while p + 4 <= len(body):
            code, ln = struct.unpack_from("<HH", body, p)
            if code == 0:
                break
            val = body[p + 4:p + 4 + ln]
            pad = (4 - ln % 4) % 4
            found.append((btype, code, val))
            p += 4 + ln + pad

    # EPB: interface_id(4) ts_hi(4) ts_lo(4) caplen(4) origlen(4) data[caplen] then options
    if btype == 6 and len(body) >= 20:
        caplen = struct.unpack_from("<I", body, 12)[0]
        p = 20 + caplen + ((4 - caplen % 4) % 4 if caplen % 4 else 0)
        while p + 4 <= len(body):
            code, ln = struct.unpack_from("<HH", body, p)
            if code == 0:
                break
            val = body[p + 4:p + 4 + ln]
            found.append((btype, code, val))
            p += 4 + (ln + ((4 - ln % 4) % 4 if ln % 4 else 0))

    off += blen

print(f"[*] block type counts: { {hex(k): v for k, v in counts.items()} }")
print(f"[*] {len(found)} options parsed")
seen = set()
for btype, code, val in found:
    k = (btype, code, val)
    if k in seen:
        continue
    seen.add(k)
    printable = val.decode("utf-8", "replace")
    print(f"  block={hex(btype)} code={code:#06x} len={len(val)}")
    print(f"    hex  = {val.hex()}")
    print(f"    text = {printable!r}")
