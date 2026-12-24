import json,numpy as np
from pathlib import Path
d=json.loads(Path('P751.json').read_text())
def mesh(n):
 m=d[n];return np.array(m['vertices'])[np.array(m['faces'])]
def cut(t,n,h):
 z=t@n-h;idx=(z.min(1)<0)&(z.max(1)>=0);q=t[idx];u=z[idx];v=np.roll(u,-1,axis=1)
 def pts(k):
  i,j=np.where(k);return q[i,j]+(np.roll(q,-1,axis=1)[i,j]-q[i,j])*(u[i,j]/(u[i,j]-v[i,j]))[:,None]
 return np.stack([pts((u<0)&(v>=0)),pts((u>=0)&(v<0))],axis=1)
if __name__=='__main__':
 out=[]
 for name in ['P289_0','P340_Arc']:
  t=mesh(name);out.append(name)
  for z in np.arange(69.01,29,-2):
   a=cut(t,np.array([0,0,1]),z);p=a.reshape(-1,3)
   out.append(str(int(z))+' '+str(p.min(0)[:2].round(1))+' '+str(p.max(0)[:2].round(1))+' '+str(np.round(abs(np.sum(np.cross(a[:,0],a[:,1])[:,2]))/2,2)))
 Path('P754.txt').write_text('\n'.join(out))
