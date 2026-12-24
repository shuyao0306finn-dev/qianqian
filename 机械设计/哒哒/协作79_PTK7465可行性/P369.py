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
for mode,step,opt in [(0.5,0,0),(0,0,0),(1,0,0)]+[(.5,s,t)for s in [.2,.1,.5]for t in [0,1]]:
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
     cost=(E**2).sum(axis=1)+.00025*(D**2).sum(axis=1)/np.radians(.2)**2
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
 out.append(dict(step=step,opt=opt,min_swing=min(gaps),min_margin=mn,p95=float(np.percentile(sl,95)),mode=mode,ends=ends,horizontal_misfit_mm=mx,ground_mm=ground,max_path_error_mm=err))
 save('P369.json',out)
 if opt:save(f'P369_{step}.json',seq)
r=json.loads((folder/'P367_32_-3_0.25.json').read_text())
X=np.array([[0.]*14]+[q['x'] for q in r['path']])
C=np.array([mass_centers(x,mats(x))[0]for x in X])
res={}
for fps in [10,20,32,40,64]:
 acc=np.diff(np.concatenate([C[-2:-1]+[0,3,0],C,C[1:2]-[0,3,0]]),n=2,axis=0)*fps**2
 F=(acc+[0,0,9806.65])*nom[None,:,None]*1e-6
 total=F.sum(axis=1);Q=(C[:,:,:2]*F[:,:,2:3]-C[:,:,2:3]*F[:,:,:2]).sum(axis=1)/total[:,2:3]
 zmp=[];angles=[];mu=[];maxK=[];maxB=[]
 for k,x in enumerate(X[1:],1):
  ids=[i for i in range(4)if i!=r['path'][k-1]['leg']]
  p=coords(x,sole(x,full));eq=ConvexHull(p[ids,:2]).equations
  zmp.append(float(min(-eq[:,:2]@Q[k]-eq[:,2])))
  mu.append(float(np.linalg.norm(total[k,:2])/total[k,2]))
  if len(ids)!=3:continue
  R=np.zeros((4,3));R[ids]=np.linalg.solve(np.vstack([np.ones(3),p[ids,:2].T]),np.r_[1,Q[k]])[:,None]*total[k]
  B,H,K=mats(x)
  for j in range(4):
   h=B@hp[j]+x[:3];kn=B@(hp[j]+H[j]@(kp[j]-hp[j]))+x[:3]
   for origin,gs,axis,out in [(h,[f'hip_{j}',f'knee_{j}'],B[:,2],maxB),(kn,[f'knee_{j}'],B@H[j]@ka[j],maxK)]:
    mask=[g in gs for g in groups]
    M=(np.cross(p[j]-origin,R[j])-np.cross(C[k,mask]-origin,F[k,mask]).sum(axis=0))/1000
    out.append(float(abs(M@axis)if out is maxK else np.linalg.norm(M-axis*(M@axis))))
 res[fps]=dict(min_edge_mm=min(zmp),frame=np.argmin(zmp).item()+2,min_mu_lower_bound=max(mu),max_knee_Nm=max(maxK),max_bending_Nm=max(maxB),min_normal_N=float(total[:,2].min()))
save('P370.json',dict(approx=res,peak_deg=np.max(abs(np.degrees(X[:,6:])),axis=0).tolist(),static={key:max(abs(v) for q in r['path']if q['leg']!=-1 for v in q[key])for key in ['forces_N','hip_bending_Nm','knee_Nm']}))
