import json,numpy as np
from pathlib import Path
d=list(json.loads(Path('P1268.json').read_text()).values())
b=np.array(sum(d[:2],[]));w=np.array(sum(d[2:],[]))
def gap(a,b):return (abs(a[...,:3]-b[...,:3])-(a[...,3:]+b[...,3:])/2).max(-1)
dist=gap(w[:,None],w)
s=np.linalg.norm(w[:,:3]-[-19.25,-10,80.25],axis=1)[:,None]+np.linalg.norm(w[:,:3]-[21,-1,77],axis=1)
out=[]
for a in b:
 m=gap(a,w)>=1
 ok=m[:,None]&m&(dist>=1)
 if not ok.any():continue
 i,j=np.unravel_index(np.where(ok,s,1e5).argmin(),s.shape)
 out.append([float(s[i,j]+abs(a[0])*.2+abs(a[1])*.25),a.tolist(),w[i].tolist(),w[j].tolist()])
Path('P1269.json').write_text(json.dumps(sorted(out)))
Path('P1269.txt').write_text(str((len(b),len(w),len(out),sorted(out)[:2],np.min(w,0),np.max(w,0))))
