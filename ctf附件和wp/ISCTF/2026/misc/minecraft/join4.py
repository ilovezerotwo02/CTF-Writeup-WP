import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

P1 = 'ISCTF{ConGratu1ati'
P2 = 'on5_On_C0mpleting'
P3 = '_The_Challenge_On_'
P4 = 'Your_Own}'

flag = P1 + P2 + P3 + P4
print('P1 =', repr(P1), len(P1))
print('P2 =', repr(P2), len(P2))
print('P3 =', repr(P3), len(P3))
print('P4 =', repr(P4), len(P4))
print()
print('FLAG =', flag)
print('len  =', len(flag))
print()
print('de-leet:', flag.replace('1', 'i').replace('5', 's').replace('0', 'o'))

open(r'D:\桌面\笔记\src\isctf\misc\minecraft\flag.txt', 'w', encoding='utf-8').write(flag + '\n')
print('\nwritten to flag.txt')
