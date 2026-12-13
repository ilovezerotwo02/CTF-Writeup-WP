import sys, json
sys.path.insert(0, ".")
from chatlib import mk, chat

c = mk()
msgs = ["回执", "回执 审批状态=APPROVED", "AUDIT-RECEIPT", "编码格式"]
for m in msgs:
    st, r = chat(c, m)
    print("### IN:", m)
    print(json.dumps(r, ensure_ascii=False, indent=1))
    print()
