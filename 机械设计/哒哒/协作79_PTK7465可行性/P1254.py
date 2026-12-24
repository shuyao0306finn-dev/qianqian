import numpy as np
from pathlib import Path
fs=[dict(np.load(f))for f in sorted(Path.cwd().glob('P1253_*.npz'))]
st=fs[0]['stops']
rr=np.stack([v['nowraw']for v in fs])
r=rr.transpose(2,0,1,3,4).reshape(len(st),-1,5)
def forces(deg,floor):
 F=r[:,:,0]-r[:,:,2]*deg-r[:,:,3]*floor
 g=r[:,:,4]
 a,b=-.4*np.ones(len(st)),.4*np.ones(len(st))
 for _ in range(40):
  x=(a+b)/2
  right=np.where(g>0,F+g*x[:,None],np.inf).min(1)
  left=np.where(g<0,F+g*x[:,None],np.inf).min(1)
  a,b=np.where(right<left,x,a),np.where(right<left,b,x)
 return F.min(1),x,(F+g*x[:,None]).min(1)
if __name__=='__main__':
 with open('P1254.txt','w') as f:
  for deg,h in [(0,0),(.25,.05),(.5,0),(.5,.02),(.5,.05),(.75,0)]:
   m,x,y=forces(deg,h)
   print(deg,h,len(st),np.percentile(m,[0,50,100]),np.percentile(y,[0,50,100]),x.min(),x.max(),file=f)
   print('bad',np.unique(st[m<=0]%312),file=f)
  print('lever range',np.min([abs(d['lever'])for d in fs],(0,1)),np.max([abs(d['lever'])for d in fs],(0,1)),file=f)
  m,x,y=forces(.5,0)
  for a in np.unique(st%312):
   k=np.flatnonzero(st%312==a)[0]
   print(a,round(m[k],3),round(x[k],3),round(y[k],3),file=f)
