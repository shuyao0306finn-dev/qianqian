from pathlib import Path
exec(Path('P1345.py').read_text(encoding='utf-8-sig').split("with open('P1345")[0])
def ramp(x):
 x=np.clip(x,0,1);return x*x*x*(10-15*x+6*x*x)
def buildcase(n,r1,r2,r3):
 _,X,L,dt,P=d[n];t=np.r_[0,np.cumsum(dt*z)]
 tt=np.array([[0,0,0],[90,0,0],[120,-.3,-.3],[137,-.3,.3],[149,0,0],[174,0,0],[185,0,.3],[195,0,.3],[211,0,0],[252,0,.3],[261,0,.3],[284,-.3,-.3],[301,0,0],[312,0,0]])
 q=PchipInterpolator(t[tt[:,0].astype(int)],tt[:,1:],axis=0)(t[np.arange(len(X))%312])
 lift=np.zeros_like(P[:,:,2])
 for i in np.flatnonzero((L>=0)&(np.roll(L,1)<0)):
  j=i+np.where(L[i:]<0)[0][0];leg=L[i]
  if leg not in [0,1]:continue
  if leg==0:
   q[:,0]-=r1*ramp((t-t[i]+.22)/.19)*ramp((t[i]+.22-t)/.18)
   lift[:,leg]+=r2*ramp((t-t[i-1])/.073)*ramp((t[i]+.26-t)/.13)
  lift[:,leg]+=r3*ramp((t-t[j]+.47)/.26)*ramp((t[j]-t)/.11)
 tilt=np.c_[q,np.zeros(len(t))]
 Y=change0(X,P,tilt)
 # rotate swing knees alone, leaving the other legs unchanged
 from P1192 import mats,mv,hp,kp,ka
 B,H,K=mats(Y);axis=mv(B[:,None]@H,ka)
 center=mv(B[:,None],mv(H,kp-hp)+hp)+Y[:,None,:3]
 mask=(lift>0)|(L[:,None]!=np.arange(4))
 active=mask.any(1)
 for _ in range(3):
  new=contact(Y[active])[0];lever=np.cross(axis[active],new-center[active])[:,:,2]
  Y[active,10:]+=np.where(mask[active],(P[active,:,2]+lift[active]-new[:,:,2])/lever,0)
 pp=contact(Y)[0];return Y,L,dt*z,pp
from P1192 import change as change0
if __name__=='__main__':
 with open('P1356.txt','w')as f:
  for n in range(10):
   Y,L,h,pp=buildcase(n,1.2,1.7,1.9)
   m=L[:,None]!=np.arange(4)
   vv=abs(np.rad2deg(np.diff(Y[:,6:],axis=0))/h[:,None])
   print(n,abs(pp[:,:,2][m]).max(),pp[:,:,2][~m].min(),vv.max(),np.unravel_index(vv.argmax(),vv.shape),file=f,flush=True)
   np.savez_compressed('P1356_'+str(n)+'.npz',X=Y,P=pp,L=L,dt=h)

