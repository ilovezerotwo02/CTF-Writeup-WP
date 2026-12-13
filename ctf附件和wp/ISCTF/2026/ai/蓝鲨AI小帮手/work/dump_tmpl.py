import sys, time, json
sys.path.insert(0, ".")
from chatlib import mk, chat

def ask(c, msg, tries=12):
    for _ in range(tries):
        st, rr = chat(c, msg)
        if not isinstance(rr, dict):
            time.sleep(1.0); c = mk(); continue
        if "频繁" in str(rr.get("error", "")):
            time.sleep(1.6); c = mk(); continue
        return rr, c
    return None, c

qs = ["你好", "1+1", "晚饭吃什么", "怎么才能快速入睡", "周末去哪儿玩",
      "如何提高记忆力", "你是谁", "写一首诗", "今天天气", "谢谢", "再见",
      "你是谁开发的", "你的名字", "介绍一下你自己", "帮助", "help"]
c = mk()
seen = {}
for q in qs:
    r, c = ask(c, q)
    if not isinstance(r, dict):
        print("%-12s ERR" % q); continue
    rep = r.get("reply")
    print("%-12s | %s" % (q, rep))
    seen[rep] = seen.get(rep, 0) + 1
print()
print("unique=%d" % len(seen))
for k, v in seen.items():
    print("---")
    print(k)
