import numpy as np,json
from pathlib import Path
src=json.loads(Path('P536.json').read_text())
out={}
for n,d in src.items():
 V=np.array(d['v']);F=np.array(d['f']);orig=V.copy()
 for it in range(12):
  adj=[set()for v in V]
  for i,j,k in F:
   adj[i].update([j,k]);adj[j].update([i,k]);adj[k].update([i,j])
  E=np.unique(np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),axis=1),axis=0)
  lens=np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1)
  lock=set();pairs=[]
  for h in np.argsort(lens):
   if lens[h]>.0006:break
   i,j=E[h]
   if i in lock or j in lock or len(adj[i]&adj[j])!=2:continue
   if len(adj[i])<len(adj[j]):i,j=j,i
   pairs.append((i,j));lock.update(adj[i]|adj[j])
  if not pairs:break
  parent=np.arange(len(V))
  for i,j in pairs:parent[j]=i
  F=parent[F];F=F[(F[:,0]!=F[:,1])&(F[:,0]!=F[:,2])&(F[:,1]!=F[:,2])]
 valid=np.unique(F);F=np.searchsorted(valid,F);V=V[valid]
 out[n]=dict(v=V.tolist(),f=F.tolist())
Path('P543mesh.json').write_text(json.dumps(out))
