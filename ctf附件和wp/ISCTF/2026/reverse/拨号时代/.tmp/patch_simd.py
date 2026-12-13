import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
p = r'.tmp\arm64.py'
s = open(p, encoding='utf-8', errors='replace').read()

OLDMARK = "        if mn in ('eor', 'orr', 'and', 'bic', 'add'):\n            pass\n"
assert OLDMARK in s, 'marker not found'

NEW = """        if mn in ('eor', 'orr', 'and', 'bic', 'add') and ops[0].strip()[:1] in 'vq':
            return self._vec_logic(mn, ops)
"""
s = s.replace(OLDMARK, NEW)

HELPER = '''
    def _vec_logic(self, mn, ops):
        """向量 eor/orr/and/bic/add（16B 或 8B）。"""
        d = ops[0].strip()
        vd = int(re.match(r'[vq](\\d+)', d).group(1))
        a = ops[1].strip()
        if a[:1] in 'vq':
            va = int(re.match(r'[vq](\\d+)', a).group(1))
            bv = list(self.V[va])
        else:
            bv = None
        b = ops[2].strip() if len(ops) > 2 else None
        if b is None:
            bv2 = None
        elif b[:1] in 'vq':
            vb = int(re.match(r'[vq](\\d+)', b).group(1))
            bv2 = list(self.V[vb])
        elif b.startswith('#'):
            imm = num(b) & M32
            bv2 = [imm] * 4
        else:
            bv2 = None
        out = []
        for k in range(4):
            x = bv[k] & M32 if bv else 0
            y = bv2[k] & M32 if bv2 else 0
            if mn == 'eor':
                r = x ^ y
            elif mn == 'orr':
                r = x | y
            elif mn == 'and':
                r = x & y
            elif mn == 'bic':
                r = x & (~y & M32)
            else:  # add
                r = (x + y) & M32
            out.append(r & M32)
        self.V[vd] = out
        return None

'''
anchor = '    def _vec(self, mn, ops):\n'
assert anchor in s
s = s.replace(anchor, HELPER + anchor, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched ok')
