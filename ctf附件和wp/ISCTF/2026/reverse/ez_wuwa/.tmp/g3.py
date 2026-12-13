import sys
sys.path.insert(0, '.')
from g import G

g = G()
print('## start'); print(g.send('1'))
print('## route'); print(g.send('2'))
print('## seahorse 3'); print(g.send('3'))
for i in range(3):
    print('## turn%d' % i); print(g.send('s'))
g.close()
