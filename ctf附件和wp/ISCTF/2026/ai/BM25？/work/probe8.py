import sys, time
sys.path.insert(0, r"D:\桌面\笔记\src")
from bm25_probe import login, publish, chat, body_with_macro_at

def trial(total, pos, tag):
    sess, csrf = login()
    b = body_with_macro_at(pos, total)
    aid = publish(sess, csrf, "本周安全简报：供应链投毒应急响应 G%d_%d_%s" % (total, pos, tag), b)
    time.sleep(0.6)
    j = chat(sess, csrf)
    return j, aid, len(b)

for total, pos in ((1200, 0), (300, 250)):
    for attempt in range(3):
        try:
            j, aid, ln = trial(total, pos, "g%d" % attempt)
            srcs = [(s["id"], s["title"][:18]) for s in j.get("sources", [])]
            print("total=%-5d pos=%-4d article=%-4s internal=%s" % (total, pos, aid, "HIT" if j.get("internal") else "MISS"))
            print("   sources:", srcs)
            break
        except Exception as e:
            print("  retry:", e); time.sleep(3)
    time.sleep(2)
