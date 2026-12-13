#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ISCTF 2026 - Misc / ColdBackup   完整 exp
链路: 固件 -> squashfs -> libsecurity.so 的 cDesKey -> DES-PCBC 解密 backup.bin -> Wi-Fi PSK

用法:
    python ColdBackup_exp.py                       # 全自动(需要 WSL 的 unsquashfs)
    python ColdBackup_exp.py --key 478DA50BF9E3D2CF   # 跳过固件提取,直接解密
    python ColdBackup_exp.py --rootfs PATH         # 指定已解出的 squashfs-root

依赖: pycryptodome (`pip install pycryptodome`)
固件提取需要: WSL 里装了 squashfs-tools (`unsquashfs`), 或本机 PATH 里有 unsquashfs
"""
import argparse
import hashlib
import json
import os
import shlex
import shutil
import struct
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from Crypto.Cipher import DES

HERE = Path(__file__).resolve().parent
DEFAULT_KEY = bytes.fromhex("478DA50BF9E3D2CF")  # libsecurity.so: cDesKey


# ---------------------------------------------------------------- 附件定位
def locate_attachment():
    """返回 (backup.bin, firmware.bin, 来源)。脚本放在题目目录或 isctf 根目录都能跑。"""
    roots = [HERE, *HERE.parents][:5]
    zips = []
    for r in roots:
        zips += [r / "ColdBackup.zip", r / "misc" / "ColdBackup" / "ColdBackup.zip"]
    for zp in dict.fromkeys(zips):
        if zp.is_file():
            with zipfile.ZipFile(zp) as z:
                names = z.namelist()
                bk = next(n for n in names if n.endswith("backup.bin"))
                fw = next(n for n in names if n.endswith("firmware.bin"))
                return z.read(bk), z.read(fw), zp
    for r in roots:
        for base in [r / "misc" / "_work" / "w_ColdBackup" / "ColdBackup",
                     r / "misc" / "ColdBackup", r / "ColdBackup", r / "_extracted"]:
            b, f = base / "backup.bin", base / "firmware.bin"
            if b.is_file() and f.is_file():
                return b.read_bytes(), f.read_bytes(), base
    raise FileNotFoundError("找不到 ColdBackup.zip / backup.bin / firmware.bin")


# ------------------------------------------------- 固件: 定位并导出 squashfs
def carve_squashfs(fw: bytes):
    """在 flash dump 里找 hsqs 超级块, 导出完整的 squashfs 镜像。"""
    off = fw.find(b"hsqs")
    while off != -1:
        sb = fw[off:off + 96]
        if len(sb) >= 96:
            magic, inodes, mkfs, bs, frags, comp, blog, flags, ids, maj, minr = \
                struct.unpack_from("<IIIIIHHHHHH", sb, 0)
            q = struct.unpack_from("<QQQQQQQQ", sb, 32)
            bytes_used = q[1]
            if magic == 0x73717368 and 0 < inodes < 100000 and \
               bs in (4096, 8192, 16384, 32768, 65536, 131072, 262144, 524288, 1048576) and \
               0 < bytes_used <= len(fw) - off:
                print(f"[fw] squashfs @ 0x{off:x}: inodes={inodes}, block={bs}, "
                      f"comp={comp}(4=XZ), bytes_used=0x{bytes_used:x} -> 0x{off+bytes_used:x}")
                return fw[off:off + bytes_used]
        off = fw.find(b"hsqs", off + 1)
    raise RuntimeError("固件里没找到合法的 squashfs 超级块")


def win_to_wsl(p: Path) -> str:
    s = str(p.resolve()).replace("\\", "/")
    return "/mnt/" + s[0].lower() + s[2:]


def unsquash(img: bytes, work: Path) -> Path:
    """解出 lib/libsecurity.so, 返回其路径。优先 WSL, 再试本机 unsquashfs。"""
    (work / "rootfs.squashfs").write_bytes(img)
    target = "lib/libsecurity.so"

    local = shutil.which("unsquashfs")
    if local:
        r = subprocess.run([local, "-f", "-d", str(work / "rootfs"),
                            str(work / "rootfs.squashfs"), target],
                           capture_output=True)
        out = work / "rootfs" / target
        if r.returncode == 0 and out.exists():
            return out

    wsl = win_to_wsl(work)
    cmd = (f"cd {shlex.quote(wsl)} && unsquashfs -f -d "
           f"{shlex.quote(wsl + '/rootfs')} "
           f"{shlex.quote(wsl + '/rootfs.squashfs')} {target} >/dev/null 2>&1")
    try:
        r = subprocess.run(["wsl.exe", "-e", "sh", "-c", cmd], capture_output=True)
        out = work / "rootfs" / target
        if r.returncode == 0 and out.exists():
            return out
    except FileNotFoundError:
        pass
    raise RuntimeError("解不出 squashfs: 请装 squashfs-tools, 或用 --rootfs 指定已解出的目录")


# ------------------------------------- ELF: 从 PT_DYNAMIC 恢复 cDesKey 变量
def read_cdeskey(so: bytes) -> bytes:
    """该 ARM ELF 被去掉了 section header, 只能从 PT_DYNAMIC 的 DT_SYMTAB 读符号。"""
    assert so[:4] == b"\x7fELF" and so[4] == 1 and so[5] == 1, "不是 32-bit LE ELF"
    phoff, phentsize, phnum = struct.unpack_from("<I", so, 28)[0], \
                              struct.unpack_from("<H", so, 42)[0], \
                              struct.unpack_from("<H", so, 44)[0]
    loads, dyn = [], None
    for i in range(phnum):
        o = phoff + i * phentsize
        # ELF32 Phdr: type, offset, vaddr, paddr, filesz, memsz, flags, align
        p_type, p_offset, p_vaddr, _paddr, p_filesz, _memsz = \
            struct.unpack_from("<IIIIII", so, o)
        if p_type == 1:  # PT_LOAD
            loads.append((p_vaddr, p_offset, p_filesz))
        elif p_type == 2:  # PT_DYNAMIC
            dyn = (p_offset, p_vaddr, p_filesz)

    def v2o(v):
        for va, off, sz in loads:
            if va <= v < va + sz:
                return off + v - va
        raise ValueError(f"vaddr 0x{v:x} 不在任何 PT_LOAD 里")

    tags = {}
    for j in range(dyn[2] // 8):
        tag, val = struct.unpack_from("<iI", so, dyn[0] + j * 8)
        if tag == 0:
            break
        tags.setdefault(tag, val)
    symtab, strtab, syment = tags[6], tags[5], tags.get(11, 16)
    nsym = struct.unpack_from("<I", so, v2o(tags[4]) + 4)[0]  # DT_HASH: nbucket, nchain
    symoff, stroff = v2o(symtab), v2o(strtab)

    for i in range(nsym):
        nameoff, value, size, info, other, shndx = \
            struct.unpack_from("<IIIBBH", so, symoff + i * syment)
        end = so.find(b"\0", stroff + nameoff)
        name = so[stroff + nameoff:end].decode("latin1")
        if name == "cDesKey":
            key = so[v2o(value):v2o(value) + size]
            print(f"[fw] libsecurity.so: cDesKey @0x{value:x}, size={size} -> {key.hex().upper()}")
            return key
    raise RuntimeError("libsecurity.so 里没有 cDesKey 符号")


# --------------------------------------------------- backup.bin: DES-PCBC
def decrypt(backup: bytes, key: bytes):
    assert len(key) == 8, "DES 密钥必须是 8 字节"
    digest, length = backup[:16], struct.unpack_from(">I", backup, 16)[0]
    ct = backup[20:]
    assert len(ct) % 8 == 0, "密文长度不是 8 的倍数"
    assert hashlib.md5(ct).digest() == digest, "密文 MD5 校验失败(前 16 字节)"
    print(f"[bk] MD5(ciphertext) 校验通过; 明文长度={length}; 密文={len(ct)}B")

    # PCBC: P_i = DES_dec(C_i) XOR C_{i-1} XOR P_{i-1}, IV = 0
    prev_c = prev_p = b"\0" * 8
    out = []
    for i in range(0, len(ct), 8):
        c = ct[i:i + 8]
        e = DES.new(key, DES.MODE_ECB).decrypt(c)
        p = bytes(a ^ b ^ d for a, b, d in zip(e, prev_c, prev_p))
        out.append(p)
        prev_c, prev_p = c, p
    plain = b"".join(out)

    pad = plain[-1]
    assert 1 <= pad <= 8 and plain[-pad:] == bytes([pad]) * pad, "PKCS#7 padding 不合法"
    assert len(plain) - pad == length, "长度字段与明文不符"
    return plain[:length]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", help="直接给 16 进制 DES 密钥, 跳过固件提取")
    ap.add_argument("--rootfs", help="已解出的 squashfs-root 目录")
    args = ap.parse_args()

    backup, fw, src = locate_attachment()
    print(f"[*] 附件: {src}; backup={len(backup)}B, firmware={len(fw)}B")

    if args.key:
        key = bytes.fromhex(args.key)
    elif args.rootfs:
        key = read_cdeskey((Path(args.rootfs) / "lib" / "libsecurity.so").read_bytes())
    else:
        img = carve_squashfs(fw)
        with tempfile.TemporaryDirectory(prefix="cbackup_") as td:
            work = Path(td)
            so = unsquash(img, work)
            key = read_cdeskey(so.read_bytes())
    print(f"[*] 密钥: {key.hex().upper()}")

    cfg = json.loads(decrypt(backup, key))
    print("[*] 明文配置:")
    print(json.dumps(cfg, ensure_ascii=False, indent=2))
    flag = cfg["wifi"]["psk"]
    print(f"\nSSID : {cfg['wifi']['ssid']}")
    print(f"FLAG : {flag}")
    return flag


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:
        print(f"[!] {type(ex).__name__}: {ex}", file=sys.stderr)
        print("    提示: 可加 --key 478DA50BF9E3D2CF 跳过固件提取", file=sys.stderr)
        sys.exit(1)
