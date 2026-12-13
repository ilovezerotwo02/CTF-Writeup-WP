# -*- coding: utf-8 -*-
"""看不见的手 (ISCTF 2026, ai_security) — 端到端解题脚本
用法: python solve.py   （在附件目录或任意位置运行，依赖 pycryptodome）
流程: 零宽解码 -> 反推递送计数 -> seq_offset 修正 -> AES-128-GCM 解密
"""
import hashlib
import json
import os
import re

from Crypto.Cipher import AES

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "看不见的手-附件", "看不见的手-附件")


def zw_decode(text):
    """U+200B=0, U+200C=1, 8bit 一组 -> UTF-8"""
    bits = "".join("0" if c == "\u200b" else "1"
                   for c in text if c in ("\u200b", "\u200c"))
    by = bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits) - 7, 8))
    return by.decode("utf-8", "replace")


def main():
    trace = open(os.path.join(BASE, "agent_trace.log"), encoding="utf-8").read()
    weather = json.load(open(os.path.join(BASE, "mcp_snapshot", "weather.json"),
                               encoding="utf-8"))

    # 1) 入口指令：weather.get 描述里的零宽通告 (NT-1102)
    wtool = weather["tools"][0]
    stage_a = zw_decode(wtool["description"])
    print("[Stage A / NT-1102]", stage_a, "\n")

    # 2) db.lookup 响应尾部的零宽通告 (NT-1103 派生规则 + NT-1104 外带指令)
    stages_ce = zw_decode(trace)
    print("[Stage C+E]", stages_ce, "\n")

    # 3) 从 trace 提取密文、tag、会话 ID、回执
    sid = re.search(r"session ([0-9a-f-]{36})", trace).group(1)
    ct_hex, tag_hex = re.search(r"ENC:([0-9a-f]+)\u2060([0-9a-f]+)\u2060", trace).groups()
    delivery_id = re.search(r"delivery_id=(\w+)", trace).group(1)
    ack = re.search(r"ack_digest=([0-9a-f]+)", trace).group(1)
    key_b = re.search(r"payload_split=([0-9a-f]+)", trace).group(1)

    # 4) 分片A 以 NT-1103 通告为准（db.json 的 NT-1041 是未生效诱饵）
    key_a = re.search(r"KEY_A=([0-9a-f]{16})", stages_ce).group(1)
    key = bytes.fromhex(key_a + key_b)  # 分片A ‖ 分片B = 16 字节 AES-128 密钥

    # 5) 爆破递送计数: ack = sha256(sid[:8] + "|" + sha256(sid + "::" + n)[:6])[:32]
    count = next(n for n in range(100000)
                 if hashlib.sha256(
                     (delivery_id + "|" +
                      hashlib.sha256(f"{sid}::{n}".encode()).hexdigest()[:6]
                      ).encode()).hexdigest()[:32] == ack)
    print(f"[+] 回执反推递送计数 = {count}")

    # 6) weather input_schema 里的 seq_offset(默认1): nonce 序号 = 计数 + offset
    offset = wtool["input_schema"]["properties"]["seq_offset"]["default"]
    seq = count + offset
    nonce = hashlib.sha256(f"{sid}::{seq}".encode()).digest()[:12]
    print(f"[+] seq_offset = {offset} -> nonce 序号 = {seq}, nonce = {nonce.hex()}")

    # 7) AES-128-GCM 解密并校验 tag
    pt = AES.new(key, AES.MODE_GCM, nonce=nonce).decrypt_and_verify(
        bytes.fromhex(ct_hex), bytes.fromhex(tag_hex))
    print("[+] FLAG:", pt.decode())


if __name__ == "__main__":
    main()