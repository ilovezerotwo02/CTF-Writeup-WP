# -*- coding: utf-8 -*-
"""Find the SQL template that reproduces ALL observed sqlite errors."""
import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE posts(id INTEGER, title TEXT, tags TEXT)")
db.executemany("INSERT INTO posts VALUES(?,?,?)", [
    (1, "欢迎使用 LitePress", "php,cms"),
    (2, "深入理解 REST 批量接口", "php,rest,api"),
    (3, "PHP 7.4 安全实践小结", "php,security"),
    (4, "SQLite 在小型 CMS 中的应用", "sqlite,cms"),
    (5, "内容过滤与 XSS 防护", "security,api"),
    (6, "后台批量操作实现笔记", "api,rest"),
])

# observations: kind, detail
OBS = {
    "php": ("near", "php"), " ": ("near", "%"), "1": ("near", "1"),
    '"': ("unrec", '"\'%\' ORDER BY id DESC'), "\\": ("unrec", "\\"),
    "`": ("unrec", "`\'%\' ORDER BY id DESC"),
    "or": ("rows", 6), "--": ("rows", 6), "/*": ("rows", 6), ";": ("rows", 6),
    "%": ("rows", 0), "-": ("rows", 0), "'": ("rows", 0), "*": ("rows", 0),
    "''": ("rows", 0), "'||'": ("rows", 0), "and": ("rows", 0),
}

PREFIXES = [
    "SELECT id, title FROM posts WHERE tags LIKE '%",
    "SELECT id, title FROM posts WHERE tags LIKE %",
    "SELECT id, title FROM posts WHERE tags LIKE '%'",
    "SELECT id, title FROM posts WHERE tags LIKE '%' ",
    "SELECT id, title FROM posts WHERE tags LIKE '%'||",
    "SELECT id, title FROM posts WHERE tags LIKE '%' +",
    "SELECT id, title FROM posts WHERE tags LIKE '%' AND tags LIKE '%",
    "SELECT id, title FROM posts WHERE tags LIKE '%,%' OR tags LIKE '%",
    "SELECT id, title FROM posts WHERE tags IN ('%",
    "SELECT id, title FROM posts WHERE tags = '%",
]
SUFFIXES = [
    "%' ORDER BY id DESC",
    "' ORDER BY id DESC",
    "%' ORDER BY id DESC",
    " ORDER BY id DESC",
    "'%' ORDER BY id DESC",
    "%'",
]


def run(sql):
    try:
        return ("rows", len(db.execute(sql).fetchall()))
    except Exception as e:
        m = str(e)
        if m.startswith("near "):
            return ("near", m.split('"')[1])
        if m.startswith("unrecognized token"):
            return ("unrec", m.split('"', 1)[1].rsplit('"', 1)[0])
        return ("other", m)


best = []
for P in PREFIXES:
    for S in SUFFIXES:
        score = 0
        detail = []
        for tag, exp in OBS.items():
            got = run(P + tag + S)
            ok = got == exp
            if ok:
                score += 1
            else:
                detail.append((tag, exp, got))
        best.append((score, P, S, detail))

best.sort(key=lambda x: -x[0])
for score, P, S, detail in best[:6]:
    print("score %d/%d" % (score, len(OBS)))
    print("   P =", P)
    print("   S =", S)
    for d in detail[:6]:
        print("     mismatch", d)
