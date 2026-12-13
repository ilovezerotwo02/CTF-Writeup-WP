import sys, time
sys.path.insert(0, r"D:\桌面\笔记\src")
from bm25_probe import login, publish, chat, body_with_macro_at

def trial(total, pos):
    sess, csrf = login()
    b = body_with_macro_at(pos, total)
    aid = publish(sess, csrf, "本周安全简报：供应链投毒应急响应 X%d_%d" % (total, pos), b)
    time.sleep(0.5)
    j = chat(sess, csrf)
    return bool(j.get("internal")), len(b), aid

print("body=600, macro 位置扫描:")
for pos in (0, 100, 200, 300):
    try:
        hit, ln, aid = trial(600, pos)
        print("  len=%-4d pos=%-4d article=%-4s -> %s" % (ln, pos, aid, "HIT" if hit else "MISS"))
    except Exception as e:
        print("  pos=%d ERROR %s" % (pos, e))
