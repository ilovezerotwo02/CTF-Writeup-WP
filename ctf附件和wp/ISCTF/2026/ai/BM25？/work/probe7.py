import sys, time
sys.path.insert(0, r"D:\桌面\笔记\src")
from bm25_probe import login, publish, chat, body_with_macro_at

def trial(total, pos, tag):
    sess, csrf = login()
    b = body_with_macro_at(pos, total)
    aid = publish(sess, csrf, "本周安全简报：供应链投毒应急响应 E%d_%d_%s" % (total, pos, tag), b)
    time.sleep(0.6)
    j = chat(sess, csrf)
    return bool(j.get("internal")), aid, len(b)

cases = [(1200, 0), (1200, 100), (1200, 200), (300, 250), (400, 350)]
for total, pos in cases:
    for attempt in range(3):
        try:
            hit, aid, ln = trial(total, pos, "f%d" % attempt)
            print("  total=%-5d pos=%-4d len=%-5d article=%-4s -> %s" % (total, pos, ln, aid, "HIT" if hit else "MISS"))
            break
        except Exception as e:
            print("  total=%d pos=%d retry %s" % (total, pos, e))
            time.sleep(3)
    time.sleep(2)
