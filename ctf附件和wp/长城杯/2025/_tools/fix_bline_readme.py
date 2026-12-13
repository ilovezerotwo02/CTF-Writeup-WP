# -*- coding: utf-8 -*-
import io
p = r'D:\桌面\wp\长城杯\2025\B线-第五届京津冀蒙\README.md'
t = io.open(p, encoding='utf-8').read()

old1 = '源图片目录另有 `image 3.png`（550,019 B）、`image 4.png`（696,190 B），是原文「二、解题情况」里的**战队排名/得分总览截图**，不属于任何单题，未分发到题目目录。'
new1 = '源图片目录另有 `image 3.png`（550,019 B）、`image 4.png`（696,190 B），是原文「二、解题情况」里的**战队排名/得分总览截图**，不属于任何单题，已放入 `附件汇总\\`。'
assert old1 in t, 'old1'
t = t.replace(old1, new1)

old2 = '| `题目\\RealCheckIn-1\\attachments\\image 1.png` | 48,058 B | RealCheckIn-1（解码结果截图） |'
new2 = old2 + '\n| `附件汇总\\image 3.png` | 550,019 B | 不属单题：战队排名/得分总览 |\n| `附件汇总\\image 4.png` | 696,190 B | 不属单题：战队排名/得分总览 |'
assert old2 in t, 'old2'
t = t.replace(old2, new2)

old3 = '**1,222,094 B ≈ 1.17 MB**'
new3 = '**1,222,094 B ≈ 1.17 MB**；加上不属单题的 2 张总览截图，目录总计 **2,468,303 B ≈ 2.35 MB**'
assert old3 in t, 'old3'
t = t.replace(old3, new3)

io.open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('ok', len(t))
