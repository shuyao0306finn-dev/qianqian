from P1294 import *
from scipy.interpolate import BSpline
from scipy.optimize import least_squares
from scipy.ndimage import map_coordinates
from scipy.spatial.distance import cdist
import json
A=[[-19.5,-5,81],[-25,-5,81],[-32,-10,80],[-33,-18,79],[-33,-27,78],[-32,-32,78],[-24,-37,78],[-17,-37,78],[-10,-37,75],[-5,-36,72],[-5,-32,66],[-5,-31,59],[-5,-31,54],[-5,-31,50.75]]
B=[[-19.5,-9,81],[-23,-9,81],[-24,-14,83],[-20,-18,84],[-12,-18,84],[-6,-18,84],[-3,-21,83],[-2,-26,80],[-2,-28,74],[-2,-29,68],[-1,-31,62],[4,-31,58],[4,-31,54],[4,-31,50.75]]
def solveq(a,j):
 c=np.array(a,float)
 n=len(c);k=np.r_[[0]*3,np.linspace(0,1,n-2),[1]*3]
 spl=BSpline(k,np.eye(n),3);t=np.linspace(0,1,141)
 L,U,V=[spl(t,i) for i in range(3)]
 idx=np.ones_like(c,bool);idx[[0,-1]]=False;idx[1,1:]=False;idx[-2,:2]=False
 if j:c[1]=[-23,-11.5,81.7]
 orig=c[idx].copy()
 def fun(q,ret=False):
  c[idx]=q;x=L@c;v=U@c;speed=np.linalg.norm(v,axis=1)
  rad=speed**3/np.maximum(1e-8,np.linalg.norm(np.cross(v,V@c),axis=1))
  dist=map_coordinates(d,(x+s).T,order=1)
  if ret:return x,rad,dist
  loss=np.minimum(dist-np.where(t<.12,np.minimum(2.07,-19.5-x[:,0]),2.07),0)
  return np.r_[.045*(q-orig),.008*(speed-speed.mean()),np.minimum(rad-7,0)*2,15*loss,10*np.minimum(-19.5-x[t<.08,0],0),10*np.minimum(x[:,2]-50.75,0)]
 q=least_squares(fun,orig,max_nfev=150).x
 x,r,z=fun(q,True)
 return BSpline(k,c,3)(np.linspace(0,1,901)),float(r.min()),float(z[10:].min()),c.tolist()
out=[]
with open('P1297.txt','w')as f:
 for j,a in enumerate([A,B]):
  x,r,z,c=solveq(a,j);print(r,z,np.linalg.norm(np.diff(x,axis=0),axis=1).sum(),np.round(c,2),file=f);out.append(x.tolist())
 print(cdist(*out).min(),file=f)
Path('P1297.json').write_text(json.dumps(out))

