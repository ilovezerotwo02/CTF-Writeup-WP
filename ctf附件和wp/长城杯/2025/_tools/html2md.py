# -*- coding: utf-8 -*-
"""把抓下来的 HTML 文章页转成 Markdown（保留标题层级 / 代码块 / 图片）。
用法: python html2md.py <html> <out.md> [selector]

v2 修正：
1. 代码块常见「左侧行号 gutter + 右侧代码」两列 <table>，旧版会转成 markdown 表格并把
   行号数字串粘进代码。现在先把 gutter 列删掉，只保留代码列。
2. highlight.js 用 <br> 分行，get_text() 直接拼接会丢换行。先把 <br> 换成换行符。
3. 优先从 code 元素的 class（language-xxx / lang-xxx / hljs xxx）取语言标注。
"""
import sys, re, io
from bs4 import BeautifulSoup, NavigableString
from markdownify import MarkdownConverter

CANDIDATES = [
    "article", "div.post-content", "div.entry-content", "div.article-content",
    "div#content_views", "div.blog-content-box", "div.post", "main",
    "div#article_content", "div.content", "div.markdown-body",
]


class C(MarkdownConverter):
    def convert_pre(self, el, text, parent_tags=None, **kw):
        code = el.get_text()
        lang = ""
        holder = el
        for c in el.find_all("code"):
            holder = c
            break
        cls = " ".join(holder.get("class") or []) if holder is not el else ""
        m = re.search(r"(?:language|lang)-([\w+#.-]+)", cls)
        if m:
            lang = m.group(1)
        else:
            m2 = re.search(r"\bhljs\s+([\w+#.-]+)", cls)
            if m2:
                lang = m2.group(1)
        code = code.replace("\u00a0", " ")
        code = re.sub(r"\n{3,}", "\n\n", code)
        return "\n\n```" + lang + "\n" + code.strip("\n") + "\n```\n\n"

    def convert_img(self, el, text, parent_tags=None, **kw):
        src = el.get("src") or ""
        alt = el.get("alt") or "image"
        return "![%s](%s)" % (alt, src)


def strip_gutter(soup):
    """删掉代码表格的行号列，并把 br 变成换行"""
    for td in soup.select("td.gutter, td.linenos, td.line-numbers, pre.lineno"):
        td.decompose()
    for g in soup.select("div.gutter, div.line-numbers"):
        g.decompose()
    for tbl in soup.find_all("table"):
        tds = tbl.find_all("td")
        pres = tbl.find_all("pre")
        if pres and len(tds) <= 2:
            codecell = None
            for td in tds:
                if td.find("code") or (td.get("class") and "code" in " ".join(td.get("class"))):
                    codecell = td
            if codecell is None and tds:
                codecell = tds[-1]
            if codecell is not None:
                tbl.replace_with(codecell.extract())
    for br in soup.find_all("br"):
        br.replace_with(NavigableString("\n"))


def pick(soup):
    best, bestlen = None, 0
    for sel in CANDIDATES:
        for node in soup.select(sel):
            t = node.get_text(" ", strip=True)
            if len(t) > bestlen:
                best, bestlen = node, len(t)
    if best is None:
        best = soup.body or soup
    return best


def main():
    src, dst = sys.argv[1], sys.argv[2]
    sel = sys.argv[3] if len(sys.argv) > 3 else None
    html = io.open(src, encoding="utf-8", errors="ignore").read()
    soup = BeautifulSoup(html, "html.parser")
    for t in soup(["script", "style", "noscript", "nav", "footer", "header", "aside", "svg"]):
        t.decompose()
    strip_gutter(soup)
    root = soup.select_one(sel) if sel else pick(soup)
    md = C(heading_style="ATX", bullets="-", strip=["span"]).convert_soup(root)
    md = re.sub(r"\n{4,}", "\n\n\n", md)
    md = re.sub(r"[ \t]+\n", "\n", md)
    io.open(dst, "w", encoding="utf-8").write(md)
    print("wrote %s chars=%d" % (dst, len(md)))


if __name__ == "__main__":
    main()
