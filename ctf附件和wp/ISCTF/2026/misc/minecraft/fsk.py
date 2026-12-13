import numpy as np, sys

peaks = np.load(sys.argv[1] + '.peaks.npy')
t = peaks[:,0]; f = peaks[:,1]; mag = peaks[:,2]

# classify into two symbol sets
A, B = 1550.0, 1905.0
bits = np.where(np.abs(f-A) < np.abs(f-B), 1, 2)  # 1=A, 2=B

# run lengths
runs = []
cur = bits[0]; n = 1
for b in bits[1:]:
    if b == cur: n += 1
    else:
        runs.append((cur, n)); cur = b; n = 1
runs.append((cur, n))
print('num runs', len(runs))
from collections import Counter
print('run length histogram:', sorted(Counter(r[1] for r in runs).items())[:20])
print('symbol counts', Counter(bits.tolist()))
# print first 60 runs
print('first 60 runs:', runs[:60])
np.save(sys.argv[1] + '.bits.npy', bits)
