from pathlib import Path
p=Path(r'D:\桌面\jdxab\reverse\2_EREBOS\attachments\analysis')
a=(p/'state_full.bin').read_bytes(); b=(p/'emu_state.bin').read_bytes()
print(len(a),len(b))
first=[]
for i,(x,y) in enumerate(zip(a,b)):
 if x!=y:
  first.append(i)
  if len(first)>=40: break
print('first diffs',[(hex(i),a[i],b[i]) for i in first])
# diff ranges
ranges=[]; start=None; prev=None
for i,(x,y) in enumerate(zip(a,b)):
 if x!=y:
  if start is None:start=i
  prev=i
 elif start is not None:
  ranges.append((start,prev));start=None
if start is not None:ranges.append((start,prev))
print('ranges',[(hex(s),hex(e),e-s+1) for s,e in ranges[:30]],'count',len(ranges))
