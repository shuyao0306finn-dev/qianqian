from pathlib import Path
exec(Path('P1342.py').read_text(encoding='utf-8-sig').split('with open('+"'P1342")[0])
from P1192 import change as bend
from P1356 import ramp
def patch(y,w):
 X,L,h,P=[y[k].copy()for k in ['X','L','dt','P']]
 t=np.r_[0,np.cumsum(h)]
 for i in np.flatnonzero((L==1)&(np.roll(L,1)<0)):
  a=t-t[i]
  v=ramp((a+.20)/.17)*ramp((.19-a)/.15)
  mask=v>0
  X[mask]=bend(X[mask],P[mask],v[mask,None]*w)
  P[mask]=contact(X[mask])[0]
 return X,L,h,P
if __name__=='__main__':
 with open('P1383.txt','w') as f:
  n=1;k=721;y=np.load('P1380_1.npz')
  z=y['dt']/d[n][3]
  for w in [[-.6,0,0],[.6,0,0],[0,-.6,0],[0,.6,0],[-.6,-.6,0],[.6,-.6,0]]:
   X,L,h,P=patch(y,w)
   trial=np.repeat(X[None,k-1:k+2],256,axis=0)
   a,tip,bad,pts,C,poses=check(n,k,.5,np.repeat(S,16,axis=0),np.tile(S,(16,1)))
   print(w,np.nanmin(a),bad,tip,abs(P[:,:,2][L[:,None]!=np.arange(4)]).max(),file=f,flush=True)
