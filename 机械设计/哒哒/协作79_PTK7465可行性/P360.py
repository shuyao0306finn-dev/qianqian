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
X=np.array([[0.]*14]+[q['x'] for q in r['path']])
C=np.array([mass_centers(x,mats(x))[0]for x in X])
res={}
for fps in [10,20,32,40,64]:
 acc=np.diff(np.concatenate([C[-2:-1]+[0,1.5,0],C,C[1:2]-[0,1.5,0]]),n=2,axis=0)*fps**2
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
save('P360.json',dict(approx=res,peak_deg=np.max(abs(np.degrees(X[:,6:])),axis=0).tolist(),static={key:max(abs(v) for q in r['path']if q['leg']!=-1 for v in q[key])for key in ['forces_N','hip_bending_Nm','knee_Nm']}))
