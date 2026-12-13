# -*- coding: utf-8 -*-
"""检测 html2md 产物里的「行号 gutter 被并进代码块」污染"""
import io, re, glob, os

SRC = r'D:\桌面\wp\长城杯\2025\_repos\html'
pat_gutter = re.compile(r'^```[\w+#-]*\s*\n\s*\d{5,}', re.M)
pat_table = re.compile(r'\|\s*```')
pat_br = re.compile(r'<br>')
for fn in sorted(glob.glob(os.path.join(SRC, '*.md'))):
    t = io.open(fn, encoding='utf-8').read()
    a = len(pat_gutter.findall(t))
    b = len(pat_table.findall(t))
    c = t.count('```')
    d = len(pat_br.findall(t))
    print('%-20s gutter=%-3d tablecode=%-3d fences=%-4d br=%-3d len=%d' % (
        os.path.basename(fn), a, b, c, d, len(t)))
