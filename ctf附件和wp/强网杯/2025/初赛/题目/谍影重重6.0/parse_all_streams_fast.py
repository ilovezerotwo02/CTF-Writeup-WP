#!/usr/bin/env python3
# 谍影重重 6.0：按会话抽取 RTP 音频（W&M 思路）
# 依赖: tshark（用 Wireshark 官方版，Ubuntu 自带版本过旧不能解析 RTP）
import subprocess, struct, os, wave

PCAP = "Data.pcap"
OUT = "wav"

def dump():
    cmd = ["tshark", "-r", PCAP, "-Y", "rtp", "-T", "fields",
           "-e", "udp.srcport", "-e", "rtp.ssrc", "-e", "rtp.p_type", "-e", "data.data"]
    rows = subprocess.run(cmd, capture_output=True, text=True).stdout.splitlines()
    streams = {}
    for r in rows:
        p = r.split("\t")
        if len(p) < 4 or not p[3]:
            continue
        key = (p[0], p[1])
        streams.setdefault(key, []).append(bytes.fromhex(p[3].replace(":", "")))
    return streams

def main():
    os.makedirs(OUT, exist_ok=True)
    for (port, ssrc), chunks in dump().items():
        data = b"".join(chunks)
        fn = os.path.join(OUT, f"rtp_{port}_{ssrc}.wav")
        # 若 payload 本身是 μ-law，需先解码；若已是 L16 直接写
        with wave.open(fn, 'wb') as wf:
            wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(8000)
            wf.writeframes(data)
        print(fn, len(data))

if __name__ == '__main__':
    main()
