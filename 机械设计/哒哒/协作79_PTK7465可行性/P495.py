from pathlib import Path
import traceback,json,numpy as np
from scipy.sparse import diags,kron,eye,csr_matrix
from scipy.optimize import lsq_linear
def read(n):return json.loads(Path(n+'.json').read_text())
try:
 d=read('P494path');X=np.array(d['X']);L=np.array(d['leg']);J,V,G=np.array(read('P494geom')).transpose(1,0,2);n=len(L)
 r=read('P494_105');N=np.array(r['normals']);T=np.array(r['torques'])[:,4:]
 base=X[:,10:]-T/2
 free=np.where((L<0)&(N.min(1)>.00001))[0]
 low=np.max(np.where(V>0,-N/V,-np.inf),1)[free];high=np.min(np.where(V<0,-N/V,np.inf),1)[free]
 H=csr_matrix(((-J*V/2).flatten(),(np.arange(n*4),np.repeat(np.arange(n),4))),shape=(n*4,n))[:,free]
 D=kron(diags([1,-2,1],[0,1,2],shape=(n-2,n)),eye(4))
 from scipy.sparse import vstack
 out=[]
 for weight in [.0001,.0005,.001,.002,.004]:
  opt=lsq_linear(vstack([D@H,eye(len(free))*weight]),np.r_[-D@base.flatten(),np.zeros(len(free))],bounds=(low*.90,high*.90),tol=1e-10)
  delta=np.zeros(n);delta[free]=opt.x
  R=N+delta[:,None]*V;cmd=base+(H@opt.x).reshape(n,4)
  def motion(y):return [float(abs(np.degrees(np.diff(y,n=i,axis=0))).max()*105**i)for i in (1,2,3)]
  out.append(dict(weight=weight,success=bool(opt.success),raw=motion(base),motion=motion(cmd),minR=float(R.min()),maxR=float(R.max()),jump=float(abs(np.diff(R,axis=0)).max()),change=float(abs(R-N).max()),peak=float(abs((cmd-X[:,10:])*2).max())))
  if weight==.002:Path('P495trace.json').write_text(json.dumps(dict(normals=R.tolist(),bias_deg=np.degrees(cmd-X[:,10:]).tolist())))
 Path('P495.json').write_text(json.dumps(out,indent=1))
except:Path('P495err.txt').write_text(traceback.format_exc())



