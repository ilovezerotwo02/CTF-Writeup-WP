import sys, time
sys.path.insert(0, r"D:\桌面\笔记\src")
from bm25_probe import login, publish, chat, body_with_macro_at

def trial(total, pos, label=""):
    sess, csrf = login()
    b = body_with_macro_at(pos, total)
    aid = publish(sess, csrf, "本周安全简报：供应链投毒应急响应 L%d" % total, b)
    time.sleep(0.3)
    j = chat(sess, csrf)
    return bool(j.get("internal")), len(b), aid

for total in (200, 400, 600, 800):
    hit, ln, aid = trial(total, total // 2)
    print("total=%-5d actual=%-5d article=%-4s -> %s" % (total, ln, aid, "HIT" if hit else "MISS"))
