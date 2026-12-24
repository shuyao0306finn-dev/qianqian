from pathlib import Path
import numpy as np,json
from scipy.interpolate import BSpline
from scipy.optimize import least_squares
from scipy.ndimage import map_coordinates
from scipy.spatial.distance import cdist
D=np.load('P1305.npy');s=np.array([44,43,-48])
aa=json.loads(Path('P1297.json').read_text())+[json.loads(Path('P1285.json').read_text())[0]]
def dist(x,c,z):
 return np.linalg.norm(np.maximum(abs(x-c)-np.array(z)/2,0),axis=1)
def path(j,a,other):
 n=[14,14,11][j];k=np.r_[[0]*3,np.linspace(0,1,n-2),[1]*3]
 spl=BSpline(k,np.eye(n),3);t=np.linspace(0,1,101);orig=np.linalg.lstsq(spl(np.linspace(0,1,len(a))),a,rcond=None)[0]
 L,U,V=[spl(t,i) for i in range(3)]
 idx=np.ones_like(orig,bool);idx[[0,-1]]=False;idx[1]=False;idx[-2]=False
 total=np.linalg.norm(np.diff(a,axis=0),axis=1).sum()
 c=orig.copy();out=[]
 for step in range(1,9):
  delta=np.array([0,-1.5*max(0,step-4),1.5*step])
  c[:2]=orig[:2]+delta
  seed=c[idx].copy()
  def fun(q,ret=False):
   c[idx]=q;x=L@c;v=U@c;speed=np.linalg.norm(v,axis=1)
   R=speed**3/np.maximum(1e-8,np.linalg.norm(np.cross(v,V@c),axis=1))
   h=map_coordinates(D,(x+s).T,order=1)
   db=dist(x,np.array([2,-7,81])+delta,[43,17,7])
   df=dist(x,[-23,-13,79.5],[11,4.1,13])
   r=1.8 if j==2 else 1.45
   length=np.linalg.norm(np.diff(x,axis=0),axis=1).sum()
   if ret:return x,R.min(),length-total,h[8:-9].min(),df.min()
   loss=np.minimum(h-(r+.36),0)
   if j==2:loss[-10:]=0
   cross=np.minimum(cdist(x,other[step-1]).min(1)-3.3,0) if j==1 else [0]
   return np.r_[.025*(q-seed),.002*(speed-speed.mean()),np.minimum(R-(4.6 if j==2 else 6),0),9*loss,18*(length-total),9*np.minimum(db[7:]-r-.2,0),8*cross,10*np.minimum(df-r-.65,0)*(step==8)]
  sol=least_squares(fun,seed,max_nfev=60)
  x,*rr=fun(sol.x,True);out.append(x)
  print(j,step,np.round(rr,3),file=f,flush=True)
 return out
with open('P1313.txt','w') as f:
 out=[]
 for j,a in enumerate(aa):out.append(path(j,a,out[0] if j else []))
 np.save('P1313.npy',out)


