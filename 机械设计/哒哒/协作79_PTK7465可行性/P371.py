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
r=json.loads((folder/'P367_32_-3_0.25.json').read_text())
out=[]
import itertools
bits=np.array(list(itertools.product([0,1],repeat=8)))
for mode,step,opt in [(.5,s,t) for s in [.2,.1,.5] for t in [2,3]]:
 last=np.zeros(8);seq=[];gaps=[];bad=0;mn=999;sl=[];lag=[]
 prev=np.zeros(14);mx=0;ground=0;ends=[];phase=[];err=0
 for cycle in range(2):
  for k,q in enumerate(r['path']):
   ids=[i for i in range(4) if i!=q['leg']]
   x=prev.copy();ideal=np.array(q['x']);x[6:]=ideal[6:]
   if step:
    u=np.radians(step);x[6:]=np.round(x[6:]/u)*u
    if opt and k+1<len(r['path']):
     B,H,K=mats(ideal);P=coords(ideal,sole(ideal,full))
     J=np.zeros((4,3,8));A=np.zeros((4,3,6));A[:,:,:3]=np.eye(3)
     for i in ids:
      h=B@hp[i]+ideal[:3];kn=B@(hp[i]+H[i]@(kp[i]-hp[i]))+ideal[:3]
      J[i,:,i]=np.cross(B[:,2],P[i]-h)
      J[i,:,i+4]=np.cross(B@H[i]@ka[i],P[i]-kn)
      A[i,:,3:]=np.cross(np.eye(3),P[i]-ideal[:3]).T
     A=A[ids].reshape(-1,6);J=J[ids].reshape(-1,8)
     D=(np.floor(ideal[6:]/u)+bits)*u-ideal[6:]
     R=(D-last)@J.T;R[:,2::3]=(D@J.T)[:,2::3]
     E=R@(np.eye(len(A))-A@np.linalg.pinv(A))
     dh=D@np.stack([np.cross(B@H[i]@ka[i],P[i]-B@(hp[i]+H[i]@(kp[i]-hp[i]))-ideal[:3])[2]*np.eye(8)[4+i] for i in range(4)]).T
     Z=np.stack([np.ones(4),P[:,1],-P[:,0]],axis=1)
     V=dh-dh[:,ids]@np.linalg.pinv(Z[ids]).T@Z.T
     pen=np.sum(V[:,ids]**2,axis=1)
     if q['leg']!=-1:
      h=q['leg'];g=V[:,h]+q['z'][h]
      pen+=g**2 if (k+1)%32==0 else np.minimum(0,g-.015)**2
     cost=(E**2).sum(axis=1)+(6 if opt==2 else 18)*pen+.00018*(D**2).sum(axis=1)/np.radians(.2)**2
     x[6:]=ideal[6:]+D[cost.argmin()]
    last=x[6:]-ideal[6:]
   if cycle==0:seq.append(x[6:].tolist())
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
   err=max(err,np.linalg.norm(x[:3]-np.array(q['x'][:3])+[0,cycle*3,0]))
   sl.append(float(np.linalg.norm((coords(x,mat)[ids]-old)[:,:2],axis=1).max()))
   pp=coords(x,sole(x,full));eq=ConvexHull(pp[ids,:2]).equations
   cg=nom@mass_centers(x,mats(x))[0]/nom.sum()
   mn=min(mn,float(min(-eq[:,:2]@cg[:2]-eq[:,2])))
   if q['leg']!=-1:gaps.append(pp[q['leg'],2])
   prev=x
  ends.append(x[:6].tolist())
 out.append(dict(step=step,opt=opt,min_swing=min(np.reshape(gaps,(-1,32))[:,:31].ravel()),landing=max(abs(np.reshape(gaps,(-1,32))[:,-1])),min_margin=mn,p95=float(np.percentile(sl,95)),mode=mode,ends=ends,horizontal_misfit_mm=mx,ground_mm=ground,max_path_error_mm=err))
 save('P371.json',out)
 if opt:save(f'P371_{step}_{opt}.json',seq)
