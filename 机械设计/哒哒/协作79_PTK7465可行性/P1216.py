from P1192 import *
from scipy.sparse import coo_matrix,diags,kron,eye,vstack
from scipy.sparse.linalg import spsolve
from scipy.spatial import ConvexHull
full[:]=[h[ConvexHull(h).vertices] for h in full]
def contact(X):
 B,H,K=mats(X);R=B[:,None]@H@K
 T=mv(B[:,None],mv(H,kp-hp)+hp)+X[:,None,:3]
 A=np.stack([h[((h-kp[i])@R[:,i,2,:].T).argmin(0)] for i,h in enumerate(full)],axis=1)
 P=mv(R,A-kp)+T
 return P,A,R
def drift(X,L):
 P,A,R=contact(X);m=(L[:,None]!=np.arange(4))
 slip=np.diff(P,axis=0)-mv((R[:-1]+R[1:])/2,np.diff(A,axis=0))
 s=np.linalg.norm(slip[:,:,:2],axis=2)*(m[:-1]&m[1:])
 return [s.sum(0).round(5).tolist(),float(s.max()),float(abs(P[m,2]).max()),float(P[~m,2].min())]
def optim(X0,L,dt,step=1,limit=10):
 N=len(L);I=np.arange(N);x=X0.copy();x[:,1]+=np.linspace(0,(step-1)*(x[-1,1]-x[0,1]),N)
 pref=x.copy();scale=np.r_[np.ones(3),np.ones(3)/80,np.ones(4)/65,np.ones(4)/36]
 m=(L[:,None]!=np.arange(4));i,j=np.where(m[1:]&m[:-1]);a,b=np.where(m)
 D=kron(diags([-np.ones(N-1),np.ones(N-1)],[0,1],shape=(N-1,N)),eye(14)).tocsr()
 V=diags(np.repeat(.01/dt,14))@D
 accmat=(V[14:]-V[:-14])
 reg=diags(np.tile(np.r_[.11,.35,.15,.2,.25,.12,np.full(8,.09)],N))
 H=reg.T@reg+.3*V.T@V+90*accmat.T@accmat
 H=H+diags(np.repeat(np.where((I==0)|(I==N-1),500.,0),14))
 for r in range(limit):
  P,A,R=contact(x)
  mid=(A[1:]+A[:-1])/2
  l=np.concatenate([mid,A[-1:]]);u=np.concatenate([A[:1],mid])
  def fun(y):
   v=foot(y,A)[:,:,2]
   w=foot(y,l)[i,j,:2]-foot(y,u)[i+1,j,:2]
   return v,w
  e,w=fun(x);jac=[];j1=[];j2=[]
  for h in np.diag(scale)*1.e-5:
   y=x+h
   jac.append((foot(y,A)[:,:,2]-e)/1.e-5)
   j1.append(((foot(y,l)-foot(x,l))[i,j,:2]/1.e-5).ravel())
   j2.append(((foot(x,u)-foot(y,u))[i+1,j,:2]/1.e-5).ravel())
  def matrix(idx,v):
   return coo_matrix((np.array(v).T.ravel(),(np.arange(len(idx)).repeat(14),(idx[:,None]*14+np.arange(14)).ravel())),shape=(len(idx),N*14)).tocsr()
  J=matrix(I.repeat(4),np.array(jac).reshape(14,-1))
  K=matrix(i.repeat(2),j1)+matrix((i+1).repeat(2),j2)
  if r==0:target=np.where(m,0,np.maximum(0,e))
  z=np.where(m,10.,.3)
  J=diags(z.ravel())@J
  F=H+J.T@J+300*K.T@K
  g=H@((x-pref)/scale).ravel()+J.T@((e-target)*z).ravel()+300*K.T@w.ravel()
  dx=spsolve(F.tocsc(),-g).reshape(N,14)
  x+=dx*scale*.85
 return x
if __name__=='__main__':
 out={}
 for tag in ['1047_0','1047_4']:
  d=np.load('P1197_'+tag+'.npz');X=d['X'][:313];L=d['L'][:313];dt=d['dt'][:312]
  for step in [1,1.5,2]:
   x=optim(X,L,dt,step)
   t,G=score(x,L,dt)
   out[tag+'_'+str(step)]=[drift(X,L),drift(x,L),t.min(),int(t.argmin()),np.degrees(abs(x[:,8:10])).max(),x[-1,1]-x[0,1]]
   Path('P1216.json').write_text(json.dumps(out))
   np.savez('P1216_'+tag+'_'+str(step)+'.npz',X=x,L=L,dt=dt,P=G)
