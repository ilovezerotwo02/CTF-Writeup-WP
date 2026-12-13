"""给 arm64.py 打补丁：让 add/sub/eor/and/orr 等支持寄存器操作数的移位后缀
（`op wD, wN, wM, lsl #n` / `lsr` / `asr` / `ror`），这是 dsp_handler 里高频出现的形式。
原实现只在 ops[-1]=='lsl #n' 且 len(ops)>3 时处理 lsl，lsr/ror/asr 全部被漏掉。
"""
import re
import sys

P = r'C:\Users\ASUS\AppData\Local\Programs\DeepSeek Harness'  # unused
TARGET = r'D:\桌面\笔记\src\isctf\reverse\拨号时代\.tmp\arm64.py'

NEW_HELPER = '''
    def _shifted(self, tok, ops, i, bits):
        """解析第 i 个操作数，及其后可选得移位后缀（ops[i+1] 形如 'lsl #12'）。
        返回 (value, next_index)。"""
        v = self.get(tok) if not NUM.match(tok.replace('#', '')) else num(tok)
        nxt = i + 1
        if nxt < len(ops):
            s = ops[nxt].strip()
            m = re.match(r'^(lsl|lsr|asr|ror)\\s+#?([^\\s,]+)$', s)
            if m:
                kind, amt = m.group(1), num(m.group(2))
                mask = (1 << bits) - 1
                if kind == 'lsl':
                    v = (v << amt) & mask
                elif kind == 'lsr':
                    v = (v & mask) >> amt
                elif kind == 'asr':
                    sv = v & mask
                    if sv & (1 << (bits - 1)):
                        sv -= (1 << bits)
                    v = (sv >> amt) & mask
                else:
                    amt &= (bits - 1)
                    v &= mask
                    v = ((v >> amt) | (v << (bits - amt))) & mask if amt else v
                nxt += 1
        return v, nxt
'''

src = open(TARGET, encoding='utf-8').read()

if '_shifted' in src:
    print('already patched')
    sys.exit(0)

# 1) 插入 _shifted 辅助方法（放在 _src 之前）
anchor = '    # ---------------------------------------------------------------- helpers\n    def _src(self, tok):'
assert anchor in src
src = src.replace(anchor, NEW_HELPER + '\n' + anchor, 1)

# 2) 重写 _arith 的移位处理：把 "trailing lsl" 那套替换成通用移位
old = """    def _arith(self, mn, ops):
        dst = ops[0].strip()
        bits = 32 if (dst.startswith('w')) else 64
        # trailing "lsl #12" on an immediate operand
        sh = 0
        if len(ops) > 3 and ops[-1].strip().startswith('lsl'):
            sh = num(ops[-1].split()[1])
            ops = ops[:-1]"""
new = """    def _arith(self, mn, ops):
        dst = ops[0].strip()
        bits = 32 if (dst.startswith('w')) else 64
        sh = 0"""
assert old in src
src = src.replace(old, new, 1)

# 3) cmp/cmn：改用 _shifted
old = """        if mn in ('cmp', 'cmn'):
            bits = 32 if ops[0].strip().startswith('w') else 64
            a = self.get(ops[0])
            b, _ = self._src(ops[1])
            b <<= sh"""
new = """        if mn in ('cmp', 'cmn'):
            bits = 32 if ops[0].strip().startswith('w') else 64
            a = self.get(ops[0])
            b, _ = self._shifted(ops[1], ops, 1, bits)"""
assert old in src
src = src.replace(old, new, 1)

# 4) sub
old = """            b, _ = self._src(ops[2])
            b <<= sh
            r = (a - b) & ((1 << bits) - 1)"""
new = """            b, _ = self._shifted(ops[2], ops, 2, bits)
            r = (a - b) & ((1 << bits) - 1)"""
assert old in src
src = src.replace(old, new, 1)

# 5) add
old = """            b, _ = self._src(ops[2])
            b <<= sh
            self.set(dst, (a + b) & ((1 << bits) - 1))"""
new = """            b, _ = self._shifted(ops[2], ops, 2, bits)
            self.set(dst, (a + b) & ((1 << bits) - 1))"""
assert old in src
src = src.replace(old, new, 1)

# 6) 兜底 add/sub 带 flags
old = """        a = self.get(ops[1])
        b, _ = self._src(ops[2])
        if mn == 'subs':"""
new = """        a = self.get(ops[1])
        b, _ = self._shifted(ops[2], ops, 2, bits)
        if mn == 'subs':"""
assert old in src
src = src.replace(old, new, 1)

# 7) _logic 标量分支：支持移位后缀
old = """        a = self.get(ops[1])
        b, isimm = self._src(ops[2])
        if mn in ('and', 'ands'):"""
new = """        a = self.get(ops[1])
        b, isimm = self._shifted(ops[2], ops, 2, bits)
        if mn in ('and', 'ands'):"""
assert old in src
src = src.replace(old, new, 1)

open(TARGET, 'w', encoding='utf-8').write(src)
print('patched ok, lines =', src.count('\n') + 1)
