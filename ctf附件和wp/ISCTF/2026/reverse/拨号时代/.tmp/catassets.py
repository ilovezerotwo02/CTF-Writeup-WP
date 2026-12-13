import sys

sys.stdout.reconfigure(encoding='utf-8')
for n in ('信封接口.txt', '采集格式.txt', '许可协议与声明.txt'):
    p = r'.tmp\apk\assets' + '\\' + n
    b = open(p, 'rb').read()
    print('=' * 70)
    print(n, len(b))
    print('=' * 70)
    for enc in ('utf-8', 'gbk'):
        try:
            print(b.decode(enc))
            break
        except UnicodeDecodeError:
            continue
    print()
