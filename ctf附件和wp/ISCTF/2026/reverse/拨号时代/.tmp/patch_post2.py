import sys

sys.stdout.reconfigure(encoding='utf-8')
p = r'.tmp\arm64.py'
s = open(p, encoding='utf-8', errors='replace').read()

# _load / _store 里，split_ops 会把 "[x10], #0x1" 拆成 ops[1]='[x10]', ops[2]='#0x1'
OLD_L = """    def _load(self, mn, ops):
        dst = ops[0].strip()
        addr, post = self.addr_of(ops[1])"""
NEW_L = """    def _load(self, mn, ops):
        dst = ops[0].strip()
        ops = self._merge_post(ops)
        addr, post = self.addr_of(ops[1])"""
assert OLD_L in s
s = s.replace(OLD_L, NEW_L)

OLD_S = """    def _store(self, mn, ops):
        src = ops[0].strip()
        addr, post = self.addr_of(ops[1])"""
NEW_S = """    def _store(self, mn, ops):
        src = ops[0].strip()
        ops = self._merge_post(ops)
        addr, post = self.addr_of(ops[1])"""
assert OLD_S in s
s = s.replace(OLD_S, NEW_S)

HELPER = '''
    @staticmethod
    def _merge_post(ops):
        """split_ops 会把 '[x10], #0x1' 拆开；这里把后索引重新并回 memop。"""
        if len(ops) >= 3 and ops[1].strip().startswith('[') \\
                and ops[1].strip().endswith(']') and ops[2].strip().startswith('#'):
            return [ops[0], ops[1].strip() + ', ' + ops[2].strip()] + list(ops[3:])
        return ops

'''
anchor = '    @staticmethod\n    def _postbase(memop):'
assert anchor in s
s = s.replace(anchor, HELPER + '    @staticmethod\n    def _postbase(memop):', 1)

open(p, 'w', encoding='utf-8').write(s)
print('patched merge_post ok')
