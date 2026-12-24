from pathlib import Path
import numpy as np,json
out={}
for f in sorted(Path.cwd().glob('P1124_*.npz')):
 d=np.load(f);X=d['X'];dt=d['dt']/np.load('P1149_3.npz')['speed'];ts=np.r_[0,np.cumsum(dt)]
 def sample(at,t,q):return np.column_stack([np.interp(at,t,p)for p in q.T])
 res={}
 for T in [.003,.005,.01,.02]:
  a=[]
  for phase in np.arange(10)*T/10:
   knots=np.unique(np.r_[0,np.arange(phase,ts[-1],T),ts[-1]])
   q=sample(knots,ts,X[:,6:]);err=abs(np.degrees(sample(ts,knots,q)-X[:,6:]))
   a.append(float(err.max()))
  res[T]=[min(a),max(a)]
 out[f.stem]=res
Path('P1178.json').write_text(json.dumps(out,indent=1))
