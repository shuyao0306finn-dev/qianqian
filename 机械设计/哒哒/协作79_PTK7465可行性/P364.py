from pathlib import Path
exec(next(Path(__file__).parent.glob('P347*.py')).read_text(encoding='utf8'))
def save(n,v):
 (folder/n).write_text(json.dumps(v,indent=1),encoding='utf8')
# Lowest-point tracking. For screening reduce the hull by grid bins; verify with all vertices.
def thin(a):
 keep=np.where(a[:,2]<12)[0];p=a[keep];g=np.round(p[:,:2]*2).astype(int);idx=np.lexsort((p[:,2],g[:,0],g[:,1]))
 return p[idx[np.r_[True,np.any(np.diff(g[idx],axis=0)!=0,axis=1)]]]
feet=[thin(a)for a in full]
def sole(x,arr):
 B,H,K=mats(x);return np.array([p[(p@(B@H[i]@K[i])[2]).argmin()]for i,p in enumerate(arr)])
def coords(x,p):
 ms=mats(x);return np.vstack([fk(p[i:i+1],i,x,ms)for i in range(4)])
free=np.r_[0:3,5:14]
r=json.loads((folder/'P359_32_-1.5.json').read_text())
out=[]
mode=.5
for step in [.05,.1,.2,.5,1.]:
 prev=np.zeros(14);mx=0;ground=0;ends=[];phase=[];err=0
 for cycle in range(2):
  for k,q in enumerate(r['path']):
   ids=[i for i in range(4) if i!=q['leg']]
   x=prev.copy();x[6:]=np.radians(np.round(np.degrees(q['x'][6:])/step)*step)
   for it in range(20):
    mat=sole(prev*(1-mode)+x*mode,full)
    P=coords(x,mat)[ids];old=coords(prev,mat)[ids]
    A=coords(x,sole(x,full))[ids]
    # first solve ground roll pitch and height, then planar twist
    v=np.linalg.lstsq(np.stack([np.ones(len(ids)),A[:,1]-x[1],x[0]-A[:,0]],axis=1),-A[:,2],rcond=None)[0]
    T=P-x[:3];R=old[:,:2]-P[:,:2]-T[:,2:3]*[v[2],-v[1]]
    J=np.zeros((len(ids),2,3));J[:,:,:2]=np.eye(2);J[:,:,2]=T[:,[1,0]]*[-1,1]
    w=np.linalg.lstsq(J.reshape(-1,3),R.ravel(),rcond=None)[0]
    x[:3]+=np.r_[w[:2],v[0]]
    x[3:6]=(Rotation.from_rotvec(np.r_[v[1:],w[2]])*Rotation.from_rotvec(x[3:6])).as_rotvec()
    if max(abs(np.r_[v,w]))<1e-9:break
   mx=max(mx,np.linalg.norm((coords(x,mat)[ids]-old)[:,:2],axis=1).max())
   ground=max(ground,abs(coords(x,sole(x,full))[ids,2]).max())
   err=max(err,np.linalg.norm(x[:3]-np.array(q['x'][:3])+[0,cycle*1.5,0]))
   prev=x
  ends.append(x[:6].tolist())
 out.append(dict(step=step,mode=mode,ends=ends,horizontal_misfit_mm=mx,ground_mm=ground,max_path_error_mm=err))
 save('P364.json',out)
