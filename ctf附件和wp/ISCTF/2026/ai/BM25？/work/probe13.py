import sys, time
sys.path.insert(0, r"D:\桌面\笔记\src")
from bm25_probe import login, publish, chat, body_with_macro_at

def trial(total, pos, tag):
    sess, csrf = login()
    b = body_with_macro_at(pos, total)
    aid = publish(sess, csrf, "本周安全简报：供应链投毒应急响应 N%d_%d_%s" % (total, pos, tag), b)
    time.sleep(0.6)
    j = chat(sess, csrf)
    return bool(j.get("internal")), aid, len(b)

def run(total, pos, tag):
    for a in range(3):
        try:
            hit, aid, ln = trial(total, pos, tag + str(a))
            print("actual_len=%-5d article=%-4s -> %s" % (ln, aid, "HIT" if hit else "MISS"), flush=True)
            return
        except Exception:
            time.sleep(4)
    print("len=%d FAILED" % total, flush=True)

print("=== 精确长度边界 ===", flush=True)
for total in (1031, 1032, 1034, 1036, 1038, 1040):
    run(total, 0, "p"); time.sleep(2.0)
