from P1284 import *
from scipy.interpolate import BSpline
from scipy.optimize import least_squares
def opt(a):
 c=np.array(a,float)
 n=len(c);k=np.r_[[0]*3,np.linspace(0,1,n-2),[1]*3]
 spl=BSpline(k,np.eye(n),3);t=np.linspace(0,1,121)
 L,U,V=[spl(t,i) for i in range(3)]
 idx=np.ones_like(c,bool);idx[[0,-1]]=False;idx[[1,-2],1:]=False
 c[-2,1:]=c[-1,1:];c[1,1:]=c[0,1:];orig=c[idx].copy()
 def fun(q,ret=False):
  c[idx]=q;x=L@c;v=U@c;speed=np.linalg.norm(v,axis=1)
  rad=speed**3/np.maximum(1e-8,np.linalg.norm(np.cross(v,V@c),axis=1))
  dist=map_coordinates(D,(x+s).T,order=1)
  if ret:return x,rad,dist
  mask=x[:,0]>23.5
  loss=np.minimum(dist-np.where(mask & (x[:,1]>-10),np.minimum(2.39,x[:,0]-23.5),2.39),0)
  return np.r_[.07*(q-orig),.01*(speed-speed.mean()),np.minimum(rad-5,0),12*loss,5*np.minimum(x[1:-1,0]-(10.5 if a==A else -5),0)]
 q=least_squares(fun,orig,max_nfev=100).x
 x,r,z=fun(q,True)
 return BSpline(k,c,3)(np.linspace(0,1,501)),float(r.min()),c.tolist()
out=[]
with open('P1287.txt','w')as f:
 for a in [A,B]:
  x,r,c=opt(a);print(r,np.linalg.norm(np.diff(x,axis=0),axis=1).sum(),np.round(c,2),file=f);out.append(x.tolist())
Path('P1287.json').write_text(json.dumps(out))

