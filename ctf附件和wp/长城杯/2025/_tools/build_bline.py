# -*- coding: utf-8 -*-
"""把本地 WanTzz 战队复盘（第五届长城杯.md）按题拆解落盘。

源：D:\\桌面\\笔记\\src\\isctf\\CTF-Writeup-WP-main\\CTF-Writeup-WP-main\\ctf附件和wp\\长城杯\\2025\\第五届长城杯.md
目标：D:\\桌面\\wp\\长城杯\\2025\\B线-第五届京津冀蒙\\题目\\<题名>\\<题名>_WP.md + <题名>_题目.md + attachments\\
"""
import io, os, re, shutil

SRC_DIR = r'D:\桌面\笔记\src\isctf\CTF-Writeup-WP-main\CTF-Writeup-WP-main\ctf附件和wp\长城杯\2025'
SRC_MD = os.path.join(SRC_DIR, '第五届长城杯.md')
IMG_DIR = os.path.join(SRC_DIR, '图片和附件')
DST = r'D:\桌面\wp\长城杯\2025\B线-第五届京津冀蒙'

lines = io.open(SRC_MD, encoding='utf-8').read().split('\n')

# (题名, 方向, WP起, WP止, 题面起, 题面止, 图片列表)
CH = [
    ('文曲签学', 'Web（终端模拟器 · 目录穿越）',
     19, 39, 21, 25, ['image.png']),
    ('easy_positon', 'AI 安全（PyTorch 模型投毒）',
     43, 123, 45, 49, ['image 6.png']),
    ('Mini-modelscope', 'AI 安全（TensorFlow SavedModel 恶意计算图）',
     125, 231, 129, 139, []),
    ('大型语言模型数据投毒', 'AI 安全（PyArmor 静态脱壳）',
     233, 259, 235, 237, ['image 2.png']),
    ('RealCheckIn-1', '数据安全（流量分析 · Base64）',
     263, 280, 265, 267, ['image 5.png', 'image 1.png']),
]

EVENT = '第五届「长城杯」网络安全大赛暨京津冀蒙网络安全技能竞赛（B 线，与 CISCN 独立）'
STAGE = '初赛（2025-09 线上）'
NOW = '2026-12-13'
SRC_NOTE = '本地笔记 第五届长城杯.md（战队复盘节选，战队 WanTzz，排名 289）'

EVENT_NOTE = (
    '> **届次说明**：该复盘标题为「第五届长城杯」，题目名（文曲签学 / easy_positon / Mini-modelscope / '
    '大型语言模型数据投毒 / RealCheckIn-1）与第三届「长城杯」防护赛（暨第十九届 CISCN）2025-12-28 '
    '初赛的 32 题无一重合，因此归入 B 线第五届（2025-09 京津冀蒙），不属 A 线第三届初赛。'
    '原文件标题保留，对应关系见 `..\\README.md` 第二节。'
)

def clean(body):
    body = body.replace('(图片和附件/', '(attachments/')
    body = body.replace('图片和附件/', 'attachments/')
    # 先统一降级/规范化所有标题，再单独提升到需要的层级
    body = re.sub(r'^#{2,6}\s+', '### ', body, flags=re.M)
    for h in ['核心思路', '攻击步骤', '利用思路', '利用步骤']:
        body = re.sub(r'^###\s+' + h + r'\s*$', '## ' + h, body, flags=re.M)
    body = re.sub(r'^###\s+Step', '### Step', body, flags=re.M)
    body = re.sub(r'\n{3,}', '\n\n', body)
    return body.strip() + '\n'

def yaml(title, direction, level):
    return (
        '---\n'
        '赛事: %s\n' % EVENT +
        '年份: 2025\n'
        '阶段: %s\n' % STAGE +
        '题目: %s\n' % title +
        '方向: %s\n' % direction +
        '来源: %s\n' % SRC_NOTE +
        '抓取时间: %s\n' % NOW +
        '完整度: %s\n' % level +
        '---\n\n'
    )

def build():
    made = []
    for name, direction, a, b, ta, tb, imgs in CH:
        wp_body = clean('\n'.join(lines[a-1:b]))
        q_body = clean('\n'.join(lines[ta-1:tb]))

        d = os.path.join(DST, '题目', name)
        att = os.path.join(d, 'attachments')
        os.makedirs(att, exist_ok=True)
        for im in imgs:
            s = os.path.join(IMG_DIR, im)
            if os.path.exists(s):
                shutil.copy2(s, os.path.join(att, im))

        head = '# %s\n\n' % name
        note = ('> **来源说明**：本文节选自本地笔记 `第五届长城杯.md`（战队 WanTzz 复盘）。'
                '原文措辞未作改写，仅补 YAML 头、统一标题层级并把图片相对路径改为 `attachments/`。\n' +
                EVENT_NOTE + '\n\n')
        wp = yaml(name, direction, '完整') + head + note + wp_body
        io.open(os.path.join(d, name + '_WP.md'), 'w', encoding='utf-8', newline='\n').write(wp)

        qnote = ('> **题面来源**：第五届「长城杯」官方未公开发布题面文件；以下为战队复盘中记录的题目提示与'
                 '环境描述，原文照录。完整题面需以官方平台为准。\n' + EVENT_NOTE + '\n\n')
        q = yaml(name, direction, '仅题目描述') + head + qnote + q_body
        io.open(os.path.join(d, name + '_题目.md'), 'w', encoding='utf-8', newline='\n').write(q)

        made.append((name, len(wp), len(q), imgs))
    return made

if __name__ == '__main__':
    for name, nw, nq, imgs in build():
        print('%-22s WP=%6d  Q=%5d  imgs=%s' % (name, nw, nq, imgs))
