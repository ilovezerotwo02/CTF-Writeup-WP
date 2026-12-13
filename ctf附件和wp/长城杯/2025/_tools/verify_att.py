# -*- coding: utf-8 -*-
"""校验初赛各题 attachments 下 zip 的完整性 + 统计"""
import glob, os, zipfile

ROOT = r'D:\桌面\wp\长城杯\2025\初赛\题目'
tot = 0
rows = []
for p in sorted(glob.glob(os.path.join(ROOT, '*', 'attachments', '*'))):
    if os.path.isdir(p):
        continue
    sz = os.path.getsize(p)
    tot += sz
    name = os.path.basename(p)
    if name.lower().endswith('.zip'):
        try:
            z = zipfile.ZipFile(p)
            bad = z.testzip()
            n = len(z.namelist())
            st = 'OK(%d entries)' % n if bad is None else 'BAD:' + str(bad)
        except Exception as e:
            st = 'ERR ' + str(e)
    else:
        st = 'note'
    rows.append((os.path.basename(os.path.dirname(os.path.dirname(p))), name, sz, st))

for r in rows:
    print('%-22s %-40s %12d  %s' % r)
print('---')
print('files=%d total=%d B = %.2f MB' % (len(rows), tot, tot / 1048576.0))
