import sys, re
sys.stdout.reconfigure(encoding='utf-8')
s = open('dis.txt', encoding='utf-8', errors='replace').read().split('\n')
i = [k for k, l in enumerate(s) if l.startswith('140024250:')][0]
j = [k for k, l in enumerate(s) if l.startswith('140027700:')][0]
seg = s[i:j]
print('lines', len(seg))
for l in seg:
    st = l.strip()
    if 'cmpb' in st or 'movzbl' in st or 'cmpw' in st:
        print(l.rstrip())
