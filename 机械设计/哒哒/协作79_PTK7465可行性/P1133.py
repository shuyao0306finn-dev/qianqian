from pathlib import Path
import json,numpy as np
r={}
t=json.loads(Path("P880.json").read_text())
for f in Path.cwd().glob("P1124_*.npz"):
 d=np.load(f);X,P,L,dt=[d[k] for k in ('X','P','L','dt')]
 k=np.where(np.array(t['tag'])=='move')[0]
 z=P[k,np.array(t['leg'])[k],2]
 r[f.stem]=[float(z.min()),float(-X[-1,1]),float(dt.sum()),float(np.degrees(abs(np.diff(X[:,6:],axis=0)/dt[:,None]).max())),float(abs(X[312:624,6:]-X[:312,6:]).max()),float(dt[:759].sum())]
Path('P1133.json').write_text(json.dumps(r))
