from P754 import *
from scipy.spatial.transform import Rotation
d['new']=json.loads(Path('P758mesh.json').read_text())
def calc(name,y):
 a=cut(mesh(name),np.array([0,1,0]),y)[:,:,[0,2]]
 u,v=a[:,0],a[:,1];p=u.mean(0);u=u-p;v=v-p
 w=u[:,0]*v[:,1]-u[:,1]*v[:,0]
 w*=np.sign(w.sum());A=w.sum()/2
 c=w@(u+v)/(6*A);b=np.einsum('i,ij,ik->jk',w,u,u)*2+np.einsum('i,ij,ik->jk',w,v,v)*2+np.einsum('i,ij,ik->jk',w,u,v)+np.einsum('i,ij,ik->jk',w,v,u)
 B=b/24-A*np.outer(c,c);P=u-c;ctr=p+c
 return A,ctr,B,P
out={}
for y in [-24.01,-27.01,-30.01,-33.01,-36.01,-38.01]:
 for n in ['P340_Arc','new']:
  A,c,B,P=calc(n,y)
  W=1/max(abs(P@np.linalg.inv(B)[:,1]))
  out[f'{n}_{y}']=dict(area=A,c=c.tolist(),I=B[1,1],W=W,stress100=100/W)
Path('P851.json').write_text(json.dumps(out,indent=1))
