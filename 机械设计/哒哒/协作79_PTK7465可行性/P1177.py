from pathlib import Path
import numpy as np,json,itertools
from scipy.spatial.transform import Rotation as R
axes=json.loads(Path('P1061.json').read_text(encoding='utf-8-sig'))['axes']
r={}
for f in sorted(Path.cwd().glob('P1124_*.npz')):
 d=np.load(f);X=d['X'];P=d['P'];L=d['L'];dt=d['dt']/np.load('P1149_3.npz')['speed']
 omega=np.diff(np.degrees(X[:,6:]),axis=0)/dt[:,None]
 B=R.from_rotvec(X[:,3:6]).as_matrix()
 rr={}
 for a in [.25,.5,1.]:
  shifts=[];zs=[]
  for i,ax in enumerate(axes):
   H=R.from_rotvec(X[:,i+6:i+7]*ax['hip_axis']).as_matrix()
   p=np.array(ax['hip_mm']);u=np.array(ax['knee_mm'])-p
   loc=np.einsum('kji,kj->ki',B,P[:,i]-X[:,:3])-p
   for h,k in itertools.product([-1,1],repeat=2):
    y=R.from_rotvec(np.deg2rad(a*k)*np.array(ax['knee_axis'])).as_matrix()
    t=R.from_rotvec(np.deg2rad(a*h)*np.array(ax['hip_axis'])).as_matrix()
    shifted=np.einsum('kij,kj->ki',B,(np.einsum('kij,kj->ki',H@y@H.transpose(0,2,1),loc-H@u)+H@u)@t.T-loc)
    shifts.append(np.linalg.norm(shifted[L!=i,:2],axis=1).max());zs.append(abs(shifted[L!=i,2]).max())
  rr[a]=[max(shifts),max(zs)]
 r[f.stem]=[abs(omega).max(0).tolist(),float(dt.min()),float(dt.max()),rr]
Path('P1177.json').write_text(json.dumps(r,indent=1))

