import re
from pathlib import Path
d=Path(r'D:\桌面\EREBOS\__triage_extract__\src\erebos\loom').read_bytes()
vals=[]
for i in range(2032):
 m=re.search(rb'AttestationGuardNode_%d_([0-9a-f]+)'%i,d)
 vals.append(m.group(1).decode() if m else '')
print(vals[:10]);print([len(x) for x in vals[:10]])
