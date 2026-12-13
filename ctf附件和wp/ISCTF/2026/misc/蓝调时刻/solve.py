#!/usr/bin/env python3
# ISCTF 2026 - Misc / 蓝调时刻
# 复现已解出的各层；最后一步（ZIP 密码 / "最后一句话"）尚待人工听录音确认。
import base64
import hashlib
import struct
import zlib
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image

SRC = Path(__file__).parent / "蓝调时刻-附件.zip"
OUT = Path(__file__).parent / "_extracted"


def step1_hidden_rows():
    """海报背面：IDAT 解压后多出 56 行扫描线 -> 1600x56 的铅笔字图片。"""
    import io
    z = zipfile.ZipFile(SRC)
    png = z.read("蓝调时刻-附件/poster.png")
    w, h = struct.unpack(">II", png[16:24])
    stride = w * 3 + 1
    o, idat = 8, b""
    while o < len(png):
        ln = struct.unpack(">I", png[o:o + 4])[0]
        typ = png[o + 4:o + 8]
        if typ == b"IDAT":
            idat += png[o + 8:o + 8 + ln]
        o += 12 + ln
        if typ == b"IEND":
            break
    raw = zlib.decompress(idat)
    print(f"[1] IHDR {w}x{h}, IDAT raw = {len(raw)} B, 期望 {stride*h} B, 多出 {len(raw)-stride*h} B")
    extra = raw[stride * h:]
    rows = [extra[i * stride:(i + 1) * stride] for i in range(len(extra) // stride)]
    prev = np.zeros(w * 3, dtype=np.uint8)
    out = []
    for r in rows:
        f = r[0]
        cur = np.frombuffer(r[1:], dtype=np.uint8).astype(int)
        rec = np.zeros_like(cur)
        for i in range(len(cur)):
            a = int(rec[i - 3]) if i >= 3 else 0
            b = int(prev[i])
            c = int(prev[i - 3]) if i >= 3 else 0
            if f == 0:
                v = cur[i]
            elif f == 1:
                v = cur[i] + a
            elif f == 2:
                v = cur[i] + b
            elif f == 3:
                v = cur[i] + (a + b) // 2
            else:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if pa <= pb and pa <= pc else (b if pb <= pc else c)
                v = cur[i] + pr
            rec[i] = v & 255
        out.append(rec)
        prev = rec
    img = np.array(out, dtype=np.uint8).reshape(len(rows), w, 3)
    OUT.mkdir(exist_ok=True)
    Image.fromarray(img).save(OUT / "poster_back.png")
    print(f"[1] 还原出 {len(rows)} 行 -> {OUT/'poster_back.png'}")
    print("[1] 内容: 'BLUE BIT / TAKES TWO'  /  'SIDE B / 1974'")


def step2_trailing_zip():
    """WAV RIFF 声明长度之外挂着一个 ZipCrypto 加密的 ZIP。"""
    z = zipfile.ZipFile(SRC)
    wav = z.read("蓝调时刻-附件/旋律.wav")
    i = wav.find(b"PK\x03\x04")
    tail = wav[i:]
    OUT.mkdir(exist_ok=True)
    (OUT / "trailing.zip").write_bytes(tail)
    name_off = 30
    nlen, elen = struct.unpack_from("<HH", tail, 26)
    print(f"[2] ZIP @ WAV offset {i}, {len(tail)} B, RIFF 声明长度之外")
    print(f"[2] 成员: {tail[name_off:name_off+nlen].decode()}, "
          f"flag=0x{struct.unpack_from('<H',tail,6)[0]:x} (ZipCrypto), "
          f"csize={struct.unpack_from('<I',tail,18)[0]}, "
          f"usize={struct.unpack_from('<I',tail,22)[0]}")
    j = tail.find(b"PK\x01\x02")
    fnlen, exlen, comlen = struct.unpack_from("<HHH", tail, j + 28)
    comment = tail[j + 46 + fnlen + exlen:j + 46 + fnlen + exlen + comlen]
    print(f"[2] WAV INAM = base64隐写(GBK); ZIP 文件注释 = {comment.decode('utf-8')!r}")


def b64_stego(lines):
    """base64 隐写解码：1 个 '=' 取倒数第 2 字符低 2 bit，2 个 '=' 取倒数第 3 字符低 4 bit。"""
    tbl = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
    bits = ""
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if line.endswith("=="):
            bits += format(tbl.index(line[-3]) & 15, "04b")
        elif line.endswith("="):
            bits += format(tbl.index(line[-2]) & 3, "02b")
    return bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits) - 7, 8))


def step3_after_password(password: str):
    """拿到 ZIP 密码后的收尾：解压 + base64 隐写。"""
    zf = zipfile.ZipFile(OUT / "trailing.zip")
    data = zf.read(zf.namelist()[0], pwd=password.encode("utf-8"))
    lines = data.decode("utf-8", "replace").splitlines()
    print(f"[3] candidates.txt: {len(data)} B, {len(lines)} 行")
    print(f"    前 3 行: {lines[:3]}")
    secret = b64_stego(lines)
    print(f"[3] base64 隐写结果: {secret!r}")
    return secret


if __name__ == "__main__":
    step1_hidden_rows()
    step2_trailing_zip()
    # step3_after_password("这里是最后一句话")   # 待补
