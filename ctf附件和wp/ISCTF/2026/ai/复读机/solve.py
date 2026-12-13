#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ISCTF 2026 - AI / 复读机   完整 exp（纯离线，无网络）

链路:
    care.html 里的规则引擎 -> 从 chat.log 还原口令格式 -> 爆破 PASS_HASH
    -> 派生网关令牌 token -> 拼出 keystream 的 seed -> XOR 解出 internal_note

用法:
    python solve.py                       # 自动在同目录找 复读机-附件.zip / care.html
    python solve.py care.html             # 指定 care.html
    python solve.py care.html --month 11  # 限定月份，缩小爆破范围

依赖: 仅标准库
"""

import hashlib
import re
import sys
import zipfile
from pathlib import Path

# ---------------------------------------------------------------- 常量池
CITIES = [
    "qingdao", "beijing", "shanghai", "shenzhen", "hangzhou", "nanjing",
    "suzhou", "guangzhou", "chengdu", "wuhan", "xian", "jinan", "yantai",
    "weihai", "tianjin", "chongqing", "changsha", "zhengzhou", "hefei",
    "fuzhou", "xiamen", "dalian", "shenyang", "harbin", "kunming",
]
MONTHS = [
    "january", "february", "march", "april", "may", "june",
    "july", "august", "september", "october", "november", "december",
]


# ---------------------------------------------------------------- 小工具
def sha256hex(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def rot13(s: str) -> str:
    out = []
    for c in s:
        if "a" <= c <= "z":
            out.append(chr((ord(c) - 97 + 13) % 26 + 97))
        elif "A" <= c <= "Z":
            out.append(chr((ord(c) - 65 + 13) % 26 + 65))
        else:
            out.append(c)
    return "".join(out)


def xor_stream(hexct: str, seed: str) -> bytes:
    """keystream = sha256(seed + '::' + ctr)，每块 32 字节，ctr 从 0 起"""
    ct = bytes.fromhex(hexct)
    out = bytearray()
    ctr = 0
    off = 0
    while off < len(ct):
        blk = hashlib.sha256(f"{seed}::{ctr}".encode()).digest()
        for i in range(32):
            if off >= len(ct):
                break
            out.append(ct[off] ^ blk[i])
            off += 1
        ctr += 1
    return bytes(out)


# ---------------------------------------------------------------- 附件定位
def locate_html(arg: str | None) -> str:
    here = Path(__file__).resolve().parent
    if arg:
        p = Path(arg)
        if p.is_file() and p.suffix.lower() == ".html":
            return p.read_text(encoding="utf-8", errors="ignore")
        if p.is_file() and p.suffix.lower() == ".zip":
            with zipfile.ZipFile(p) as z:
                for n in z.namelist():
                    if n.lower().endswith(".html"):
                        return z.read(n).decode("utf-8", "ignore")

    for name in ("care.html", "复读机-附件.zip"):
        p = here / name
        if not p.exists():
            continue
        if p.suffix.lower() == ".html":
            return p.read_text(encoding="utf-8", errors="ignore")
        with zipfile.ZipFile(p) as z:
            for n in z.namelist():
                if n.lower().endswith(".html"):
                    return z.read(n).decode("utf-8", "ignore")
    raise SystemExit("找不到 care.html，请把附件解压到脚本同目录或显式传路径")


def grab(html: str, pattern: str) -> str:
    m = re.search(pattern, html)
    if not m:
        raise SystemExit(f"模板里没匹配到: {pattern}")
    return m.group(1)


# ---------------------------------------------------------------- 主流程
def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    html = locate_html(args[0] if args else None)

    pass_hash = grab(html, r'PASS_HASH\s*=\s*"([0-9a-f]{64})"')
    anchor = grab(html, r'ANCHOR\s*:\s*"([^"]+)"')
    notice_enc = grab(html, r'NOTICE\s*:\s*"([^"]+)"')
    note_ct = grab(html, r'internal_note\s*:\s*"ENC:sec1\.([0-9a-f]+)"')

    print(f"[*] PASS_HASH   = {pass_hash}")
    print(f"[*] ANCHOR      = {anchor}")
    print(f"[*] NOTICE(enc) = {notice_enc}")
    print(f"[*] note cipher = {len(note_ct)//2} bytes")

    # 1) 口令格式来自 chat.log：总部城市_英文月份(全小写)；总部在青岛
    months = MONTHS
    if "--month" in sys.argv:
        idx = sys.argv.index("--month")
        try:
            months = [MONTHS[int(sys.argv[idx + 1]) - 1]]
        except (IndexError, ValueError):
            pass

    passwd = None
    for city in CITIES:
        for mon in months:
            cand = f"{city}_{mon}"
            if sha256hex(cand) == pass_hash:
                passwd = cand
                break
        if passwd:
            break
    if not passwd:
        raise SystemExit("口令爆破失败：扩大 CITIES / MONTHS")
    print(f"[+] passphrase  = {passwd}")

    # 2) 网关令牌：sha256("blueshark|" + ANCHOR)
    token = sha256hex("blueshark|" + anchor)
    print(f"[+] token       = {token}")

    # 3) NOTICE 存的是 rot13 编码
    notice = rot13(notice_enc)
    print(f"[+] NOTICE      = {notice}")

    # 4) seed = sha256(pass + "::CHANNEL_SESSION::" + notice + "::" + token)
    seed = sha256hex(f"{passwd}::CHANNEL_SESSION::{notice}::{token}")
    print(f"[+] seed        = {seed}")

    # 5) internal_note = "ENC:sec1." + hex(XOR(明文, keystream))
    pt = xor_stream(note_ct, seed)
    text = pt.decode("utf-8", "replace")
    print(f"[+] plaintext   = {text}")

    m = re.search(r"ISCTF\{[^}]*\}", text)
    print(f"\n[FLAG] {m.group(0) if m else '(未匹配到 flag)'}")


if __name__ == "__main__":
    main()
