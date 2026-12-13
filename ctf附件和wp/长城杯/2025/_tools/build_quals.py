# -*- coding: utf-8 -*-
"""构建长城杯 2025 初赛题目目录 + _题目.md + _WP.md"""
import io, os, re, json, datetime

ROOT = r'D:\桌面\wp\长城杯\2025'
SRC  = os.path.join(ROOT, '_repos', 'html')
QUAL = os.path.join(ROOT, '初赛')
README = io.open(os.path.join(ROOT, '_repos', '2025-CCB-CISCN-Quals', 'README.md'), encoding='utf-8').read()

NOW = '2026-12-13'

# 源文件 -> (显示名, 原始 URL)
SITES = {
    'luoying.md':      ('luoy.ing（落樱）', 'https://luoy.ing/posts/ciscn-s19-quals-writeup/'),
    'moling.md':       ('blog.moling.ink（墨凌）', 'https://blog.moling.ink/articles/2025-ccb-ciscn/'),
    'c1oud.md':        ('c1oudfl0w0.github.io', 'https://c1oudfl0w0.github.io/blog/2025/12/28/CISCN-CCB2025/'),
    'chuzou.md':       ('chuzoux.top', 'https://chuzoux.top/posts/2025-ccb-ciscn-quals/'),
    'moyuin.md':       ('moyuin.top', 'https://moyuin.top/blog/'),
    'sunny.md':        ('sunnyhmz.top（VMw@r3）', 'https://sunnyhmz.top/archives/great-wall-cup-preliminary-writeup'),
    'havoc.md':        ('cnblogs / Havoc', 'https://www.cnblogs.com/Havoc/articles/19422254'),
    'aristore.md':     ('aristore.top', 'https://aristore.top/posts/CISCN2025Quals/'),
    'csdn_typo.md':    ('CSDN / XiDPPython', 'https://blog.csdn.net/XiDPPython/article/details/146384414'),
    'wx_halfinal.md':  ('微信公众号 NKPlayers/N0wayBack', 'https://mp.weixin.qq.com/s/0e8avtn3o_jZJbh3UDUdzw'),
    'yijing.md':       ('蚁景网安实验室', 'https://www.yijinglab.com/specialized/20260116083502'),
}

_cache = {}
def load(fn):
    if fn not in _cache:
        _cache[fn] = io.open(os.path.join(SRC, fn), encoding='utf-8').read().split('\n')
    return _cache[fn]

def slice_md(fn, a, b=None):
    """取 1-based 行号 a..b（含），修复站内根相对图片/链接"""
    lines = load(fn)
    seg = lines[a-1:(b if b else len(lines))]
    txt = '\n'.join(seg)
    origin = SITES[fn][1]
    m = re.match(r'(https?://[^/]+)', origin)
    if m:
        txt = re.sub(r'\]\(/(?!/)', '](' + m.group(1) + '/', txt)
    return txt.strip()

def readme_block(name):
    """从官方 README 抽出该题题面"""
    pat = re.compile(r'^###\s+' + re.escape(name) + r'\s*(?:\|\s*(\d+))?\s*$', re.M)
    m = pat.search(README)
    if not m:
        return None, None
    start = m.end()
    nxt = re.search(r'^#{2,3}\s+', README[start:], re.M)
    body = README[start:start+nxt.start()] if nxt else README[start:]
    return (m.group(1), body.strip())

# ---------------------------------------------------------------- 题目表
# 题名: (方向, [(源文件, 起, 止), ...], 完整度, 附件说明)
Q = {
 '欺诈猎手的后门陷阱': ('AI安全', [], '仅题目描述', 'AI安全-欺诈猎手的后门陷阱.zip'),
 'The Silent Heist': ('AI安全', [('moling.md',113,None),('sunny.md',411,None),('aristore.md',371,None),('yijing.md',53,113)], '完整', 'AI安全-The_Silent_Heist.zip'),

 'robo': ('PWN', [], '仅题目描述', 'PWN-robo.zip'),
 'easy_rw': ('PWN', [], '仅题目描述', 'PWN-easy_rw.zip'),
 'ram_snoop': ('PWN', [('moyuin.md',99,141)], '完整', 'PWN-ram_snoop.zip'),
 'minihttpd': ('PWN', [], '仅题目描述', 'PWN-minihttpd.zip'),
 'smart_home': ('PWN', [], '仅题目描述', 'PWN-smart_home.zip'),
 'RediShell': ('PWN', [], '仅题目描述', '无附件（远程环境）'),

 'JavaSql': ('Web安全', [], '仅题目描述', 'Web安全-JavaSql.zip'),
 '0o0o0o0o0': ('Web安全', [('c1oud.md',192,None)], '摘要', '无附件（远程环境）'),
 'AI_WAF': ('Web安全', [('c1oud.md',176,191)], '摘要', '无附件（远程环境）'),
 'complexweb': ('Web安全', [], '仅题目描述', '无附件（远程环境）'),
 'Deprecated': ('Web安全', [('c1oud.md',136,147),('moyuin.md',920,None)], '摘要', 'Web安全-Deprecated.zip'),
 'Easy_search': ('Web安全', [], '仅题目描述', '无附件（远程环境）'),
 'EzJava': ('Web安全', [('c1oud.md',148,175)], '完整', '无附件（远程环境）'),
 'hellogate': ('Web安全', [('c1oud.md',81,135),('luoying.md',5,45),('moling.md',25,42),('chuzou.md',61,134),('havoc.md',368,447)], '完整', '无附件（远程环境）'),
 'hjppx': ('Web安全', [], '仅题目描述', '无附件（远程环境）'),
 'redjs': ('Web安全', [('c1oud.md',28,80),('luoying.md',46,77),('chuzou.md',135,174),('havoc.md',346,356)], '完整', '无附件（远程环境）'),
 'dedecms': ('Web安全', [('c1oud.md',12,27),('havoc.md',357,367)], '完整', '无附件（远程环境）'),

 'ECDSA': ('密码学', [('luoying.md',141,157),('moling.md',45,48),('moyuin.md',447,575),('sunny.md',15,62),('havoc.md',10,164),('yijing.md',116,143)], '完整', '密码学-ECDSA.zip'),
 'EzFlag': ('密码学', [('luoying.md',158,198),('moling.md',49,80),('moyuin.md',576,652),('havoc.md',165,237),('yijing.md',144,239)], '完整', '密码学-EzFlag.zip'),
 'RSA_NestingDoll': ('密码学', [('moyuin.md',653,903),('sunny.md',63,242),('yijing.md',240,263)], '完整', '密码学-RSA_NestingDoll.zip'),

 'SnakeBackdoor-1': ('流量分析', [('chuzou.md',177,209),('havoc.md',450,462),('sunny.md',245,252),('aristore.md',23,42),('luoying.md',199,204),('moling.md',83,88),('moyuin.md',906,910)], '完整', '流量分析-SnakeBackdoor.zip（6 题共用）'),
 'SnakeBackdoor-2': ('流量分析', [('chuzou.md',210,230),('havoc.md',463,476),('sunny.md',253,260),('aristore.md',43,62),('luoying.md',205,210),('moling.md',89,94),('moyuin.md',911,917)], '完整', '流量分析-SnakeBackdoor.zip（6 题共用）'),
 'SnakeBackdoor-3': ('流量分析', [('chuzou.md',231,331),('havoc.md',477,564),('sunny.md',261,326),('aristore.md',63,126),('luoying.md',211,220),('moling.md',95,104)], '完整', '流量分析-SnakeBackdoor.zip（6 题共用）'),
 'SnakeBackdoor-4': ('流量分析', [('chuzou.md',332,394),('havoc.md',565,None),('sunny.md',327,408),('aristore.md',127,160),('luoying.md',221,None),('moling.md',105,110)], '完整', '流量分析-SnakeBackdoor.zip（6 题共用）'),
 'SnakeBackdoor-5': ('流量分析', [('aristore.md',161,228)], '完整', '流量分析-SnakeBackdoor.zip（6 题共用）'),
 'SnakeBackdoor-6': ('流量分析', [('aristore.md',229,368)], '完整', '流量分析-SnakeBackdoor.zip（6 题共用）'),

 'Eternum': ('逆向工程', [], '仅题目描述', '逆向工程-Eternum.zip'),
 'babygame': ('逆向工程', [('luoying.md',78,102),('havoc.md',240,267),('yijing.md',350,None)], '完整', '逆向工程-babygame.zip'),
 'wasm-login': ('逆向工程', [('luoying.md',103,140),('moyuin.md',144,444),('havoc.md',268,343),('yijing.md',266,349)], '完整', '逆向工程-wasm-login.zip'),
 'vvvmmm': ('逆向工程', [], '仅题目描述', '逆向工程-vvvmmm.zip'),
}

def yaml_head(name, direction, completeness, sources):
    src = '；'.join(sources) if sources else '官方 README（CTF-Archives/2025-CCB-CISCN-Quals）'
    return (
        '---\n'
        '赛事: 第十九届全国大学生信息安全竞赛（创新实践能力赛）暨第三届“长城杯”网数智安全大赛（防护赛）\n'
        '年份: 2025\n'
        '阶段: 初赛（2025-12-28 线上）\n'
        '题目: %s\n'
        '方向: %s\n'
        '来源: %s\n'
        '抓取时间: %s\n'
        '完整度: %s\n'
        '---\n' % (name, direction, src, NOW, completeness)
    )

def main():
    order = []
    total = 0
    for name, (direction, srcs, comp, att) in Q.items():
        count, body = readme_block(name)
        assert body is not None, 'README 缺少题面: ' + name
        d = os.path.join(QUAL, '题目', name)
        os.makedirs(d, exist_ok=True)
        os.makedirs(os.path.join(d, 'attachments'), exist_ok=True)

        # _题目.md
        t = yaml_head(name, direction, comp, [])
        t += '\n# %s\n\n' % name
        t += '- 方向：%s\n- 解出数：%s\n- 附件：%s\n\n' % (direction, count or '未标注', att)
        t += '## 题面\n\n' + body + '\n'
        io.open(os.path.join(d, name + '_题目.md'), 'w', encoding='utf-8').write(t)

        # _WP.md
        w = yaml_head(name, direction, comp, [SITES[s][0] + ' ' + SITES[s][1] for s, _, _ in srcs])
        w += '\n# %s %s Writeup\n\n' % (name, direction)
        w += '## 题面\n\n' + body + '\n\n'
        if not srcs:
            w += '## 公开题解\n\n公开题解未检索到。本题仅保留官方题面与附件信息，未编造解题步骤。\n'
        else:
            w += '## 公开题解\n\n'
            for fn, a, b in srcs:
                disp, url = SITES[fn]
                w += '### 来源：%s\n\n> 原文：%s\n\n' % (disp, url)
                w += slice_md(fn, a, b) + '\n\n'
        io.open(os.path.join(d, name + '_WP.md'), 'w', encoding='utf-8').write(w)

        order.append((direction, name, count or '', comp, att))
        total += 1
        print('OK', direction, name, comp)

    json.dump(order, io.open(os.path.join(QUAL, '_order.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('total', total)

if __name__ == '__main__':
    main()
