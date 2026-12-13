import sys
sys.path.insert(0, '.')
from g import G

g = G()
print('## start'); print(g.send('1'))
print('## route1'); print(g.send('1'))       # route 强袭
print('## seahorse?'); print(g.send('1'))
print('## team'); print(g.send('s'))
print('## turn'); print(g.send('s'))
g.close()
