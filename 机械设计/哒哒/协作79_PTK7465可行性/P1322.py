from pathlib import Path
src=Path('P1321.py').read_text(encoding='utf-8-sig').split('one=np.ones')[0]
exec(src.replace('C=solve(X)[0]','C=np.array([fk(x)[0] for x in X])'))
from scipy.optimize import linprog
one=np.ones(312);z=one.copy();free[282:285]=True
for _,j,i,*_ in plan:free[np.arange(int(j)-1,int(i)+1)%312]=False
inds=np.where(free)[0];K=len(inds);I=np.eye(312)[:,inds]
D1=np.diff(I,axis=0);D2=np.diff(D1,axis=0)
keep=np.where((margin(z).min((0,1))<1.7)&(free[np.arange(935)%312]|free[np.arange(1,936)%312]))[0]
def f(z):return margin(z,keep).reshape(-1)
with open('P1322.txt','w') as fp:
 for it in range(5):
  b=f(z);M=np.zeros((len(b),312));J=np.tile(keep%312,30)
  for parity in [0,1]:
   sel=np.arange(312)%2==parity
   M[np.arange(len(b)),J+(J%2!=parity)]=(f(z+.0001*sel)-b)/.0001
  L=M[:,inds]
  A=np.vstack([L,D1,-D1,D2,-D2])
  y=np.r_[b-L@(z[inds]-1),np.full(622,.036),np.full(620,.013)]
  c=np.r_[np.zeros(K),-1]
  res=linprog(c,np.c_[-A,np.r_[np.ones(len(b)),np.zeros(1242)]],y,A_eq=[np.r_[dt[inds],0]],b_eq=[0],bounds=[(max(-.16,v-1.07),min(.20,v-.93))for v in z[inds]]+[(0,.55)])
  assert res.success,res.message
  z[inds]=1+res.x[:-1]
  print(it,res.x[-1],f(z).min(),z.min(),z.max(),file=fp,flush=True)
  np.save('P1322.npy',z)
 print('all',margin(z).min((0,2)),file=fp)
