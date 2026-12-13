#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""侦察用：PE 头 / 节 / 导入导出表 / 已知加密常量 / 关键字符串扫描"""
import os, struct, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ["Game.exe", "RGSS103J.dll", "EXRGSSCore.bin", "exlayer.dll"]

CONSTS = {
    "AES_SBOX": bytes.fromhex("637c777bf26b6fc53001672bfed7ab76"),
    "AES_INV_SBOX": bytes.fromhex("52096ad53036a538bf40a39e81f3d7fb"),
    "AES_TE0": bytes.fromhex("c66363a5f87c7c84"),
    "AES_TD0": bytes.fromhex("51f4a750537e4160"),
    "SHA256_H": bytes.fromhex("6a09e667bb67ae853c6ef372a54ff53a51"),
    "MD5_T": bytes.fromhex("d76aa478e8c7b756"),
    "CHACHA": b"expand 32-byte k",
    "CHACHA_SIGMA": b"expand 16-byte k",
    "BLOWFISH_P": bytes.fromhex("243f6a8885a308d3"),
    "RC4_KSA": None,
    "RUBY_MARSHAL": b"\x04\x08",
    "RGSSAD": b"RGSSAD",
    "EXRGSS": b"EXRGSS",
    "ZLIB": bytes.fromhex("789c"),
}


def rva2off(rva, sections):
    for (name, va, vsz, raw, rsz) in sections:
        if va <= rva < va + max(vsz, rsz):
            return raw + (rva - va)
    return None


def parse(path):
    d = open(path, "rb").read()
    print("=" * 78)
    print(f"FILE {os.path.basename(path)}  size=0x{len(d):x} ({len(d)})")
    if d[:2] != b"MZ":
        print("  not MZ"); return d
    e_lfanew = struct.unpack_from("<I", d, 0x3c)[0]
    assert d[e_lfanew:e_lfanew+4] == b"PE\x00\x00", "no PE"
    coff = e_lfanew + 4
    machine, nsec, _, _, _, optsz, chars = struct.unpack_from("<HHIIIHH", d, coff)
    opt = coff + 20
    magic = struct.unpack_from("<H", d, opt)[0]
    is64 = magic == 0x20b
    print(f"  machine=0x{machine:x} nsec={nsec} optsz={optsz} magic=0x{magic:x} chars=0x{chars:x}")
    # data directory
    ddoff = opt + (112 if is64 else 96)
    ndd = struct.unpack_from("<I", d, opt + (108 if is64 else 92))[0]
    dirs = []
    for i in range(ndd):
        rva, sz = struct.unpack_from("<II", d, ddoff + 8*i)
        dirs.append((rva, sz))
    # sections
    secoff = opt + optsz
    sections = []
    print("  sections:")
    for i in range(nsec):
        o = secoff + 40*i
        name = d[o:o+8].rstrip(b"\x00").decode("latin1")
        vsz, va, rsz, raw = struct.unpack_from("<IIII", d, o+8)
        sections.append((name, va, vsz, raw, rsz))
        print(f"    {name:8s} VA=0x{va:08x} VSZ=0x{vsz:x} RAW=0x{raw:x} RSZ=0x{rsz:x}")

    def sname(rva):
        for (name, va, vsz, raw, rsz) in sections:
            if va <= rva < va + max(vsz, rsz):
                return name
        return "?"

    # imports
    if len(dirs) > 1 and dirs[1][0]:
        rva = dirs[1][0]
        off = rva2off(rva, sections)
        print(f"  imports (dir rva=0x{rva:x} off=0x{off:x}):")
        if off:
            i = 0
            while True:
                o = off + 20*i
                if o+20 > len(d): break
                oft, tds, fc, nmrva, ft = struct.unpack_from("<IIIII", d, o)
                if nmrva == 0 and oft == 0: break
                noff = rva2off(nmrva, sections)
                dll = d[noff:d.find(b"\x00", noff)].decode("latin1") if noff else "?"
                funcs = []
                trva = oft or ft
                toff = rva2off(trva, sections)
                if toff:
                    j = 0
                    while True:
                        v = struct.unpack_from("<I", d, toff + 4*j)[0]
                        if v == 0: break
                        if not (v & 0x80000000):
                            hoff = rva2off(v, sections)
                            if hoff:
                                fn = d[hoff+2:d.find(b"\x00", hoff+2)].decode("latin1")
                                funcs.append(fn)
                        j += 1
                        if j > 400: break
                print(f"    {dll:20s} ({len(funcs)}): {', '.join(funcs[:40])}")
                i += 1
                if i > 40: break

    # exports
    if len(dirs) > 0 and dirs[0][0]:
        rva, sz = dirs[0]
        off = rva2off(rva, sections)
        print(f"  exports (dir rva=0x{rva:x} size=0x{sz:x} off=0x{off:x}):")
        if off:
            nfun, nnam = struct.unpack_from("<II", d, off+20)
            afun = rva2off(struct.unpack_from("<I", d, off+28)[0], sections)
            anam = rva2off(struct.unpack_from("<I", d, off+32)[0], sections)
            aord = rva2off(struct.unpack_from("<I", d, off+36)[0], sections)
            dlloff = rva2off(struct.unpack_from("<I", d, off+12)[0], sections)
            dllname = d[dlloff:d.find(b"\x00", dlloff)].decode("latin1") if dlloff else "?"
            print(f"    dll={dllname} nfun={nfun} nnam={nnam}")
            for k in range(nnam):
                nrva = struct.unpack_from("<I", d, anam + 4*k)[0]
                noff = rva2off(nrva, sections)
                nm = d[noff:d.find(b"\x00", noff)].decode("latin1") if noff else "?"
                ordv = struct.unpack_from("<H", d, aord + 2*k)[0]
                erva = struct.unpack_from("<I", d, afun + 4*ordv)[0]
                print(f"      ord={ordv:3d} rva=0x{erva:08x} [{sname(erva)}] {nm}")

    # constants & strings
    print("  constants/strings found:")
    for nm, pat in CONSTS.items():
        if pat is None: continue
        poss = []
        st = 0
        while True:
            p = d.find(pat, st)
            if p < 0: break
            poss.append(p)
            st = p + 1
            if len(poss) >= 8: break
        if poss:
            print(f"    {nm:16s} @ " + ", ".join(f"0x{p:x}" for p in poss))

    # all occurrences of EXRGSS / RGSSAD with context (ascii)
    for kw in [b"EXRGSS", b"RGSSAD", b"exrgss", b"Scripts", b"rxdata", b"Marshal", b"load_data"]:
        poss = []
        st = 0
        while True:
            p = d.find(kw, st)
            if p < 0: break
            poss.append(p); st = p+1
            if len(poss) >= 20: break
        if poss:
            print(f"    kw {kw!r:14s} @ " + ", ".join(f"0x{p:x}" for p in poss))
    return d


if __name__ == "__main__":
    for f in FILES:
        p = os.path.join(BASE, f)
        if os.path.exists(p):
            parse(p)
