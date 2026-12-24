from pathlib import Path
exec(Path('P1316.py').read_text(encoding='utf-8-sig').split('plan=np')[0])
from P1192 import mats,mv,hp,kp
exec(Path('P1192.py').read_text(encoding='utf-8-sig').split('def solve(X):')[1].split(' G=[]')[0].join(['def com(X):',' return C']))
z=np.tile(np.load('P1329.npy'),3)
g=np.load('P1329all.npy')
d=list(test())
def check(n,k,deg,aa,bb):
 name,X,L,dt,P=d[n];h=dt*z
 ii=np.arange(k-1,k+2)
 poses=np.tile(X[ii],(4,1,1))
 poses[:,:,6:10]+=np.deg2rad(deg*np.array(aa))[:,None,None]
 poses[:,:,10:]+=np.deg2rad(deg*np.array(bb))[:,None,None]
 Y=poses.reshape(-1,14);C=com(Y).reshape(4,3,-1,3)
 tip=contact(poses[:,1])[0]
 assert np.max(abs(tip[0]-P[k]))<.0001
 E=edges(tip,np.full(4,L[k]))
 B=Rotation.from_rotvec(X[k,3:6]).as_matrix()
 idx=[];alt=[]
 for i,o in enumerate(rows):
  key=o['name']
  if not key.startswith(('E02','W')):continue
  v=corners*(2 if key.startswith('E02') else ([25,25,10]if key=='Wout' else 6))
  if key=='W1':v=np.vstack([v,v+[-3,15,3]])
  idx.append(i);alt.append(C[:,:,i:i+1]+v@Rotation.from_rotvec(X[ii,3:6]).as_matrix().transpose(0,2,1))
 starts=np.cumsum([len(rows)]+[p.shape[2]for p in alt])[:-1]
 q=np.concatenate([C]+alt,2);p=q[:,1];ans=[]
 for a,b in [(1,1),(.95,.95),(.95,1.05),(1.05,.95),(1.05,1.05)]:
  l=h[k-1]*a;r=h[k]*b;u=(p-q[:,0])/l;v=(q[:,2]-p)/r
  acc=2*(v-u)/(l+r);br=-(u*r+v*l)/(l+r)/.3
  for F in [acc,acc+br,br]:
   F=F+[0,0,9806.65];V=-(E[:,:,:2]@(p[:,:,:2]*F[:,:,2:]-p[:,:,2:]*F[:,:,:2]).transpose(0,2,1)+E[:,:,2:]*F[:,None,:,2])
   w=V[:,:,:len(lo)].copy();w[:,:,idx]=np.minimum.reduceat(V[:,:,len(lo):],starts-len(lo),axis=2)
   ans.append((w*np.where(w<0,hi,lo)).sum(2).min(1)/(nom.sum()*9806.65))
 m=np.arange(4)!=L[k]
 return np.min(ans,0),np.max(abs(tip[:,m,2]),1),np.max(np.linalg.norm(tip[:,m,:2]-tip[0,m,:2],axis=2),1)
with open('P1337.txt','w')as f:
 for n in range(10):
  k=g[:,:,n].argmin() if False else np.unravel_index(g[:,n].argmin(),g[:,n].shape)[2]+1
  for deg in [.25,.5]:
   a,b,c=check(n,k,deg,[0,1,-1,0],[0,0,0,1])
   assert abs(a[0]-g[:,n].min())<1e-5
   print(n,k,deg,a.round(4),b.round(3),c.round(3),file=f,flush=True)
