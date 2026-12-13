import json
import math

d = json.load(open('src/数据/曲线簿.json', encoding='utf-8'))
N = int(d['order'])
M = [[int(x) for x in row] for row in d['matrix']]


def analy(m):
    import sympy
    S = sympy.Matrix(m).smith_normal_form().evalf() if False else None
    from sympy.matrices.normalforms import smith_normal_form
    S = smith_normal_form(sympy.Matrix(m), domain=sympy.ZZ)
    return [abs(int(S[i, i])) for i in range(len(m))]


import sympy
ds = analy(M)
print('SNF diag', ds)
print('gcd with N:', [math.gcd(x, N) for x in ds])
# 若某 d_i 与 N 不互素, mod N 秩亏
print('--- 检查 mod 小素数秩 ---')
import numpy as np
for q in [2, 5, 7]:
    A = np.array([[x % q for x in r] for r in M], dtype=int)
    # rank over GF(q) via sympy
    print('q=%d rank=%d' % (q, sympy.Matrix(A.tolist()).rank()))
