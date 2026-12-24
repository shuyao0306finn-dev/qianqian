from pathlib import Path
exec(Path('P1316.py').read_text(encoding='utf-8-sig').split('plan=np')[0])
plan=np.loadtxt('P1318.csv',delimiter=',',skiprows=1)
data=list(test())
dt=data[0][3][:312]
assert all(np.allclose(d,np.tile(dt,3)) for n,X,L,d,P in data)
free=np.zeros(312,bool);free[92:139]=True;free[230:282]=True
for _,j,i,*_ in plan:
 free[np.arange(int(j)-1,int(i)+1)%312]=False
def calc(x,y):
 ans=[]
 for n,X,L,d,P in data:
  C=solve(X)[0];E=edges(P,L);B=Rotation.from_rotvec(X[:,3:6]).as_matrix()
  idx=[ids[0]]+[i for i,r in enumerate(rows)if r['name'].startswith('W')]
  q=[C]
  for j,i in enumerate(idx):
   name=rows[i]['name'];z=corners*(2 if j==0 else ([25,25,10] if name=='Wout' else 6))
   if name=='W1':z=np.vstack([z,z+[-3,15,3]])
   q.append(C[:,i:i+1]+z@B.transpose(0,2,1))
  ans.append((np.concatenate(q,axis=1),E))
 return ans,idx,np.cumsum([v.shape[1]for v in q])[:-1]
def margin(mult,keep=None):
 h=dt*mult
 l=np.tile(h,3)[:-1,None,None];r=np.tile(h,3)[1:,None,None]
 if keep is not None:l=l[keep];r=r[keep]
 res=[]
 for Q,E in inputs:
  p=Q[1:-1];e=E[1:-1];dp=np.diff(Q,axis=0);u=dp[:-1];v=dp[1:]
  if keep is not None:p=p[keep];e=e[keep];u=u[keep];v=v[keep]
  a=2*(v/r-u/l)/(l+r);br=-(u/l*r+v/r*l)/(l+r)/.3
  rr=[]
  for f in [a,a+br,br]:
   f=f+[0,0,9806.65];z=f[:,:,2]
   V=-(e[:,:,:2]@(p[:,:,:2]*f[:,:,2:]-p[:,:,2:]*f[:,:,:2]).transpose(0,2,1)+e[:,:,2:]*z[:,None,:])
   w=V[:,:,:len(lo)].copy()
   w[:,:,idx]=np.minimum.reduceat(V[:,:,starts[0]:],starts-starts[0],axis=2)
   rr.append((w*np.where(w<0,hi,lo)).sum(2).min(1)/(nom.sum()*9806.65))
  res.append(rr)
 return np.array(res)
inputs,idx,starts=calc(0,0)
one=np.ones(312);m=margin(one);np.save('P1321.npy',m)
with open('P1321.txt','w')as f:
 print(np.where(free)[0],m.min((0,2)),file=f)
 for k in np.unique((np.where(m<.75)[2]+1)%312):
  ix=np.where((np.arange(1,936)%312)==k)[0]
  print(k,np.round(m[:,:,ix].min((0,2)),3),file=f)
