from P1328 import *
from scipy.optimize import linprog
free[174:212]=True;free[282:285]=True
for _,j,i,*_ in plan:free[np.arange(int(j)-1,int(i)+1)%312]=False
ii=np.flatnonzero(free);assert 192 in ii
I=np.eye(312)[:,ii];D1=np.diff(I,axis=0);D2=np.diff(D1,axis=0)
m=np.load('P1328.npy')
mask=np.where(m<1.25)
cc,nn,st,kk=mask
k=kk%312
t=np.array([[.95,.95],[.95,1.05],[1.05,.95],[1.05,1.05]])
x=np.array([inputs[n][0][i:i+3] for n,i in zip(nn,kk)])
e=np.array([inputs[n][1][i+1] for n,i in zip(nn,kk)])
p=x[:,1];u=p-x[:,0];v=x[:,2]-p
def val(g):
 a,b=np.tile(g*dt,3)[kk],np.tile(g*dt,3)[kk+1]
 l=(a*t[cc,k%2])[:,None,None];r=(b*t[cc,1-k%2])[:,None,None]
 f=2*(v/r-u/l)/(l+r)*(st!=2)[:,None,None]-(u/l*r+v/r*l)/(l+r)/.3*(st!=0)[:,None,None]+[0,0,9806.65]
 V=-(e[:,:,:2]@(p[:,:,:2]*f[:,:,2:]-p[:,:,2:]*f[:,:,:2]).transpose(0,2,1)+e[:,:,2:]*f[:,None,:,2])
 w=V[:,:,:len(lo)].copy()
 w[:,:,idx]=np.minimum.reduceat(V[:,:,starts[0]:],starts-starts[0],axis=2)
 return (w*np.where(w<0,hi,lo)).sum(2).min(1)/(nom.sum()*9806.65)
assert abs(val(z)-m[mask]).max()<1e-6
K=len(ii)
with open('P1329.txt','w')as fp:
 for it in range(9):
  b=val(z);M=np.zeros((len(b),312))
  for h in [0,1]:
   M[np.arange(len(b)),(k+(k%2!=h))%312]=(val(z+.00001*(np.arange(312)%2==h))-b)/.00001
  L=M[:,ii];A=np.vstack([L,D1,-D1,D2,-D2])
  y=np.r_[b-L@(z[ii]-1),np.full(622,.043),np.full(620,.016)]
  res=linprog(np.r_[np.zeros(K),-1],np.c_[-A,np.r_[np.ones(len(b)),np.zeros(1242)]],y,A_eq=[np.r_[dt[ii],0]],b_eq=[0],bounds=[(max(-.16,v-1.08),min(.4,v-.92))for v in z[ii]]+[(-1,.4)])
  assert res.success,res.message
  z[ii]=1+res.x[:-1]
  print(it,res.x[-1],val(z).min(),z.min(),z.max(),file=fp,flush=True)
  np.save('P1329.npy',z)
 g=robust(z);np.save('P1329all.npy',g)
 print('all',g.min((0,1,3)),np.unique((np.where(g<0)[3]+1)%312),file=fp)
