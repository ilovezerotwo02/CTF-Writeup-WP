import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
p = r'.tmp\arm64.py'
s = open(p, encoding='utf-8', errors='replace').read()

OLD = """        val = mem_rd(self, addr, size)
        self.set(dst, val)
        if post:
            b = ops[1].split(',')[0].strip().lstrip('[').strip()
            self.set(b, addr + post[0])
        return None"""
NEW = """        val = mem_rd(self, addr, size)
        self.set(dst, val)
        if post:
            b = self._postbase(ops[1])
            self.set(b, (addr + post[0]) & M64)
        return None"""
assert OLD in s
s = s.replace(OLD, NEW)

HELPER = '''
    @staticmethod
    def _postbase(memop):
        """从 '[x10], #0x1' 里取出基址寄存器名 'x10'。"""
        inner = memop.strip()
        i = inner.find(']')
        return inner[1:i].split(',')[0].strip()

'''
anchor = '    def _load(self, mn, ops):\n'
assert anchor in s
s = s.replace(anchor, HELPER + anchor, 1)

# b-register 分支里的旧解析也统一
OLD2 = """            if post:
                self.set(ops[1].split(',')[0].strip().split('[')[1].strip().split(',')[0].strip(),
                         addr + post[0])
            return None"""
NEW2 = """            if post:
                self.set(self._postbase(ops[1]), (addr + post[0]) & M64)
            return None"""
if OLD2 in s:
    s = s.replace(OLD2, NEW2)

open(p, 'w', encoding='utf-8').write(s)
print('patched post-index ok')
