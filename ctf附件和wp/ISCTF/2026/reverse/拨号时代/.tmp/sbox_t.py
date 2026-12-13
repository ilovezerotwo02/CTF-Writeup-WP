import aesgcm

S = aesgcm.SBOX
print('len', len(S), 'unique', len(set(S)), 'missing', [hex(i) for i in range(256) if i not in set(S)][:20])
for i, v in enumerate(S):
    if aesgcm.INV_SBOX[v] != i:
        print('inv mismatch at', i)
        break
print('S0', hex(S[0]), 'S1', hex(S[1]), 'S255', hex(S[255]))
print('row0', [hex(x) for x in S[0:16]])
print('row1', [hex(x) for x in S[16:32]])
