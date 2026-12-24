from pathlib import Path
exec(Path('P1342.py').read_text(encoding='utf-8-sig').split('with open('+"'P1342")[0])
src=Path('P1342.py').read_text(encoding='utf-8-sig')
exec('def bend'+extra_src.replace(' tilt=',' P=P.copy();P[:,:,2]+=lift\n tilt='))
from scipy.interpolate import PchipInterpolator
with open('P1349.csv','w')as f:
 print('case,mode,err_mm,dq_deg,minZ,peakDPS,min_margin',file=f)
 for n,(_,X,L,dt,P) in enumerate(d):
  u=np.arange(len(X))%312
  tt=np.array([[0,0,0],[90,0,0],[120,-.3,-.3],[132,-.45,.35],[137,-.45,.35],[140,-.6,0],[151,0,0],[174,0,0],[186,0,.3],[190,0,.3],[219,-1.2,0],[232,-1.2,0],[248,0,.3],[258,0,.3],[261,0,.3],[280,-.35,-.3],[284,-.35,-.3],[301,0,0],[312,0,0]])
  q=PchipInterpolator(tt[:,0],tt[:,1:],axis=0)(u)
  tilt=np.c_[q,np.zeros(len(u))]
  swing=L[:,None]==np.arange(4)
  lift=swing*PchipInterpolator([0,113,136,140,145,226,229,231,249,260,284,289,312],[0,0,1.9,1.9,0,0,1.9,1.9,0,0,1.9,0,0])(u)[:,None]
  Y=bend(X,P,tilt)
  pp=contact(Y)[0];h=dt*z
  m=~swing
  for label,A,T0 in [('old',X,P),('new',Y,pp)]:
   v=abs(np.diff(A[:,6:],axis=0))/h[:,None]
   print(n,label,abs(T0[:,:,2][m]).max(),abs(np.rad2deg(A[:,6:]-X[:,6:])).max(),T0[:,:,2][swing].min(),np.rad2deg(v.max()),'pending',sep=',',file=f,flush=True)
  np.savez_compressed('P1349_'+str(n)+'.npz',X=Y,P=pp,L=L,dt=h)

