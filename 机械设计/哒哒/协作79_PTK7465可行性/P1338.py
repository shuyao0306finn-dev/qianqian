from pathlib import Path
s=Path('P1337.py').read_text(encoding='utf-8-sig').split("with open('P1337")[0]
a=s.index(" poses=np.tile");b=s.index(" idx=[]",a)
s=s[:a]+''' assert L[k]>=0
 N=len(aa);poses=np.tile(X[ii],(N,1,1))
 poses[:,:,6:10]+=np.deg2rad(deg*np.array(aa))[:,None,:]
 poses[:,:,10:]+=np.deg2rad(deg*np.array(bb))[:,None,:]
 m=np.arange(4)!=L[k]
 for it in range(6):
  tip=contact(poses[:,1])[0];w=tip[:,m]
  normal=np.cross(w[:,1]-w[:,0],w[:,2]-w[:,0]);normal*=np.sign(normal[:,2:3]);normal/=np.linalg.norm(normal,axis=1)[:,None]
  ax=np.cross(normal,[0,0,1]);ang=np.arcsin(np.linalg.norm(ax,axis=1))
  rot=Rotation.from_rotvec(ax*(ang/np.maximum(1e-14,np.linalg.norm(ax,axis=1)))[:,None])
  center=poses[:,1:2,:3].copy()
  poses[:,:,:3]=(poses[:,:,:3]-center)@rot.as_matrix().transpose(0,2,1)+center
  poses[:,:,2]-=w[:,:,2].mean(1)[:,None]
  for j in range(3):poses[:,j,3:6]=(rot*Rotation.from_rotvec(poses[:,j,3:6])).as_rotvec()
 tip=contact(poses[:,1])[0]
 assert abs(tip[:,m,2]).max()<.0001
 assert tip[:,~m,2].min()>0
 C=com(poses.reshape(-1,14)).reshape(N,3,-1,3)
 E=edges(tip,np.full(N,L[k]))
'''+s[b:]
s=s.replace('v@Rotation.from_rotvec(X[ii,3:6]).as_matrix().transpose(0,2,1)','v@Rotation.from_rotvec(poses[:,:,3:6].reshape(-1,3)).as_matrix().reshape(N,3,3,3).swapaxes(-1,-2)').replace('for F in [acc,acc+br,br]:','for F in [acc,acc+br,br,0*acc]:')
s=s[:s.index(' return np.min(ans')]+''' return np.array(ans).reshape(5,4,N),tip[:,~m,2].min()
'''
exec(s)
import itertools
S=np.array(list(itertools.product([-1.,1.],repeat=4)))
Z=np.zeros_like(S)
aa=np.vstack([Z[:1],Z,S]);bb=np.vstack([Z[:1],S,Z])
with open('P1338.txt','w') as f:
 for n in [3,8,0,1,2,4,5,6,7,9]:
  k=np.unravel_index(g[:,n].argmin(),g[:,n].shape)[2]+1
  for deg in [.1,.25,.5]:
   a,tip=check(n,k,deg,aa,bb)
   print(n,k,deg,*np.round([a[:,:,0].min(),a[:,:,:17].min(),a[:,:,17:].min(),a[:,3].min(),a[:,3,16].min(),a[:,:,16].min(),tip],5),file=f,flush=True)
