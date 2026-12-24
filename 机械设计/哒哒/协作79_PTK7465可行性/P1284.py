from P1280 import *
from scipy.interpolate import CubicSpline
from scipy.ndimage import map_coordinates
from pathlib import Path
import json
A=[[23.5,-7,81],[26,-7,81],[27.3,-8.5,81.5],[27,-13,82.35],[25,-17.5,83],[21,-19,83.2],[16,-19.5,83.2],[13.7,-22,82.9],[13,-26,82],[12.5,-28,80],[10.5,-28,79]]
B=[[1.5,-29,79],[-.5,-29.5,79],[-2.8,-31.5,79],[-5,-32,79]]
def smooth(a):
 r=np.r_[0,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
 t=np.linspace(0,r[-1],int(r[-1]*14))
 spl=CubicSpline(r,a,bc_type=((1,[1 if a==A else -1,0,0]),(1,[-1,0,0])))
 x=spl(t);v=spl(t,1)
 R=np.linalg.norm(v,axis=1)**3/np.linalg.norm(np.cross(v,spl(t,2)),axis=1)
 return x,R
if __name__=='__main__':
 out=[]
 with open('P1284.txt','w')as f:
  for a in [A,B]:
   x,R=smooth(a);out.append(x.tolist())
   print(np.linalg.norm(np.diff(x,axis=0),axis=1).sum(),R.min(),x[R.argmin()],file=f)
   for pt in x[::32]:print(pt.round(2),map_coordinates(D,(pt+s)[:,None],order=1),file=f)
 Path('P1284.json').write_text(json.dumps(out))
