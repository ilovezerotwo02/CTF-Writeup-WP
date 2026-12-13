# -*- coding: utf-8 -*-
"""把抓下来的 HTML 文章页转成 Markdown（保留标题层级 / 代码块 / 图片）。
用法: python html2md.py <html> <out.md> [selector]
selector 为 CSS 选择器，省略则自动挑选正文容器。
"""
import sys, re, io
from bs4 import BeautifulSoup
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
        for c in el.find_all("code"):
            cls = " ".join(c.get("class") or [])
            m = re.search(r"language-([\w+#-]+)", cls)
            if m:
                lang = m.group(1)
                break
        return "\n\n```" + lang + "\n" + code.strip("\n") + "\n```\n\n"

    def convert_img(self, el, text, parent_tags=None, **kw):
        src = el.get("src") or ""
        alt = el.get("alt") or "image"
        return "![%s](%s)" % (alt, src)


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
    root = soup.select_one(sel) if sel else pick(soup)
    md = C(heading_style="ATX", bullets="-", strip=["span"]).convert_soup(root)
    md = re.sub(r"\n{4,}", "\n\n\n", md)
    md = re.sub(r"[ \t]+\n", "\n", md)
    io.open(dst, "w", encoding="utf-8").write(md)
    print("wrote %s chars=%d" % (dst, len(md)))


if __name__ == "__main__":
    main()
