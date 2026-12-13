# -*- coding: utf-8 -*-
"""检查转换后 markdown 的代码块污染：gutter 行号粘连 / 代码被塞进表格单元格。"""
import io, re, glob, os

BACKTICK3 = "`" * 3


def report(path):
    lines = io.open(path, encoding="utf-8", errors="ignore").read().split("\n")
    gutter = 0
    tablecode = 0
    hits = []
    for i, l in enumerate(lines):
        if re.match(r"^" + BACKTICK3 + r"[\w+#.-]*\s*$", l):
            if i + 1 < len(lines) and re.match(r"^\s*\d{5,}", lines[i + 1]):
                gutter += 1
                hits.append(("gutter", i + 1, lines[i + 1][:90]))
        if re.search(r"\|\s*" + BACKTICK3, l):
            tablecode += 1
            hits.append(("tablecode", i + 1, l[:140]))
    return gutter, tablecode, len(lines), hits


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    files = sorted(glob.glob(os.path.join(here, "*.md")))
    for f in files:
        g, t, n, hits = report(f)
        print("%-20s gutter=%-2d tablecode=%-2d lines=%d" % (os.path.basename(f), g, t, n))
        for kind, ln, txt in hits[:6]:
            print("    %-9s L%-5d %s" % (kind, ln, txt))


if __name__ == "__main__":
    main()
