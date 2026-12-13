#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract BLE L2CAP stream from the pcapng (link type 251 = bluetooth LE LL)
and look for readable structure."""
import struct
from pathlib import Path

PCAP = Path(r"D:\桌面\jdxab\misc\103_Glass-Relay\work\incident.pcapng")


def parse_pcapng(path):
    data = path.read_bytes()
    off, n = 0, len(data)
    ifaces, pkts = [], []
    while off + 8 <= n:
        btype, blen = struct.unpack_from("<II", data, off)
        if blen < 12 or off + blen > n:
            break
        body = data[off + 8:off + blen - 4]
        if btype == 1:
            ifaces.append(struct.unpack_from("<H", body, 0)[0])
        elif btype == 6:
            ifid, tsh, tsl, caplen, _o = struct.unpack_from("<IIIII", body, 0)
            pkts.append((ifid, (tsh << 32) | tsl, body[20:20 + caplen]))
        off += blen
    return ifaces, pkts


def main():
    ifaces, pkts = parse_pcapng(PCAP)
    print(f"[*] ifaces {ifaces}, pkts {len(pkts)}")
    ble_idx = ifaces.index(251) if 251 in ifaces else None
    if ble_idx is None:
        print("[!] no BLE interface")
        return

    ble = [(ts, p) for ifid, ts, p in pkts if ifid == ble_idx]
    print(f"[*] BLE packets {len(ble)}")

    # BLE LL data PDU: [access addr 4][header 2][length L][payload L][crc 3]
    streams = {}
    for ts, p in ble:
        if len(p) < 7:
            continue
        aa = struct.unpack_from("<I", p, 0)[0]
        hdr = struct.unpack_from("<H", p, 4)[0]
        plen = hdr & 0xFF
        llid = hdr & 0x3
        payload = p[6:6 + plen]
        streams.setdefault(aa, []).append((ts, llid, payload))

    print(f"[*] access addresses: {[hex(k) for k in streams]}")
    for aa, frames in streams.items():
        print(f"\n=== AA {aa:#x}: {len(frames)} frames")
        llids = {}
        for _, llid, _pl in frames:
            llids[llid] = llids.get(llid, 0) + 1
        print(f"    LLID counts: {llids}")
        # reassemble: LLID 2 = start, 1 = continuation
        msgs, cur = [], None
        for ts, llid, payload in frames:
            if llid == 2:
                if cur:
                    msgs.append(cur)
                cur = bytearray(payload)
            elif llid == 1:
                if cur is not None:
                    cur += payload
            elif llid == 3:
                if cur:
                    msgs.append(cur)
                cur = bytearray(payload)
        if cur:
            msgs.append(cur)
        tot = sum(len(m) for m in msgs)
        print(f"    reassembled {len(msgs)} messages, {tot} bytes")
        for i, m in enumerate(msgs[:8]):
            print(f"      msg{i}: len={len(m)} {bytes(m[:40]).hex()}  "
                  f"ascii={bytes(m[:40])!r}")

        blob = b"".join(bytes(m) for m in msgs)
        (Path(__file__).parent / f"ble_{aa:08x}.bin").write_bytes(blob)
        print(f"    saved ble_{aa:08x}.bin ({len(blob)} bytes)")


if __name__ == "__main__":
    main()
