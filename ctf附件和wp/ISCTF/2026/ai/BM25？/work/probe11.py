import sys, time
sys.path.insert(0, r"D:\桌面\笔记\src")
from bm25_probe import login, publish, chat, body_with_macro_at

def trial(total, pos, tag):
    sess, csrf = login()
    b = body_with_macro_at(pos, total)
    aid = publish(sess, csrf, "本周安全简报：供应链投毒应急响应 J%d_%d_%s" % (total, pos, tag), b)
    time.sleep(0.6)
    j = chat(sess, csrf)
    srcs = [s["id"] for s in j.get("sources", [])]
    return bool(j.get("internal")), aid, len(b), (aid in srcs)

def run(total, pos, tag):
    for a in range(3):
        try:
            hit, aid, ln, t3 = trial(total, pos, tag + str(a))
            print("total=%-5d pos=%-4d len=%-5d article=%-4s top3=%-5s -> %s"
                  % (total, pos, ln, aid, t3, "HIT" if hit else "MISS"), flush=True)
            return
        except Exception as e:
            time.sleep(4)
    print("total=%d pos=%d FAILED" % (total, pos), flush=True)

print("=== 验证窗口是否固定 240 字（total=900）===", flush=True)
run(900, 210, "w1"); time.sleep(2.0)
run(900, 213, "w2"); time.sleep(2.0)
print("=== 总长上限 1024? ===", flush=True)
run(1030, 0, "c1"); time.sleep(2.0)
run(1020, 0, "c2")
