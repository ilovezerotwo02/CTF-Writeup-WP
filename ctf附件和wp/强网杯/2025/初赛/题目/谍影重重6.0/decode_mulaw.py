#!/usr/bin/env python3
# 谍影重重 6.0：μ-law payload -> wav（jiegec 版，Redbud）
import numpy as np, wave, sys, subprocess

# 1) 用 tshark 导出所有 UDP payload（保留原始字节）
#    tshark -r Data.pcap -T fields -e data.data | tr -d '\n' | xxd -r -p > all.bin
#    更精确的做法：按 udp.port 分组分别导出

def mulaw_to_wav(infile, outfile, rate=8000):
    data = open(infile, 'rb').read()
    arr_u8 = np.frombuffer(data, dtype=np.uint8)
    MU_LAW_BIAS = 0x84
    def dec(mu):
        mu = ~mu & 0xFF
        sign = mu & 0x80
        exponent = (mu >> 4) & 0x07
        mantissa = mu & 0x0F
        magnitude = ((mantissa << 1) + 1) << (exponent + 2)
        magnitude -= MU_LAW_BIAS
        sample = -magnitude if sign else magnitude
        return np.int16(max(-32768, min(32767, sample << 2)))
    arr = np.array([dec(int(b)) for b in arr_u8], dtype=np.int16)
    with wave.open(outfile, 'wb') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(rate)
        wf.writeframes(arr.tobytes())

if __name__ == '__main__':
    # UDP payload 结构：0-4 pktnum | 4-8 seq(+160) | 8-12 未知 | 12- 音频
    mulaw_to_wav(sys.argv[1], sys.argv[2])
