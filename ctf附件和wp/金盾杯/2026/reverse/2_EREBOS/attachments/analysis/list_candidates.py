import re
from pathlib import Path
d=Path(r'D:\桌面\EREBOS\__triage_extract__\src\erebos\loom').read_bytes()
cands=[x.decode() for x in re.findall(rb'loom ledger / spool ([0-9a-f]{64})',d)]
for i,h in enumerate(cands):
 print(i,h)
