import sys, time
sys.path.insert(0, r"D:\桌面\笔记\src")
from bm25_probe import login, publish, chat, body_with_macro_at

def trial(total, pos):
    sess, csrf = login()
    b = body_with_macro_at(pos, total)
    aid = publish(sess, csrf, "本周安全简报：供应链投毒应急响应 B%d_%d" % (total, pos), b)
    time.sleep(0.5)
    j = chat(sess, csrf)
    return bool(j.get("internal")), len(b), aid

print("boundary scan (body=600):")
for pos in (220, 230, 240, 250, 260):
    try:
        hit, ln, aid = trial(600, pos)
        print("  pos=%-4d article=%-4s -> %s" % (pos, aid, "HIT" if hit else "MISS"))
    except Exception as e:
        print("  pos=%d ERROR %s" % (pos, e))
