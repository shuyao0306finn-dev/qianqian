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
seq=json.loads((folder/'P371_0.1_3.json').read_text())
for k,q in enumerate(r['path']):
 i=q['leg']
 if i>=0 and k%32 in (0,1,29,30):seq[k][4+i]+=np.radians((.5 if k%32 in (0,30)else .2)*(1 if i in [0,3]else -1))
save("P376_angles.json",seq)
mode=.5
for step,ff in [(s,f)for s in [.1,.15,.2,.25,.3,.5]for f in [0,.2]]:
 gaps=[];mn=999;peak=0;az=np.zeros(8)
 prev=np.zeros(14);mx=0;ground=0;ends=[];phase=[];err=0
 for cycle in range(2):
  for k,q in enumerate(r['path']):
   ids=[i for i in range(4) if i!=q['leg']]
   x=prev.copy();dst=np.array(seq[k])
   diff=dst-az
   cmd=dst+np.sign(diff)*np.radians(ff/2)
   cmd=np.radians(np.rint(np.degrees(cmd)*10)/10)
   az=dst;peak=max(peak,float(np.max(abs(np.degrees(cmd[2:4])))))
   x[6:]=np.clip(prev[6:],cmd-np.radians(step/2),cmd+np.radians(step/2))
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
   pp=coords(x,sole(x,full));eq=ConvexHull(pp[ids,:2]).equations
   cg=nom@mass_centers(x,mats(x))[0]/nom.sum()
   mn=min(mn,float(min(-eq[:,:2]@cg[:2]-eq[:,2])))
   if q['leg']!=-1:gaps.append(pp[q['leg'],2])
   prev=x
  ends.append(x[:6].tolist())
 out.append(dict(width=step,ff=ff,minimum_swing=min(np.reshape(gaps,(-1,32))[:,:31].ravel()),landing=max(abs(np.reshape(gaps,(-1,32))[:,-1])),nominal=mn,peak_rear=peak,mode=mode,ends=ends,horizontal_misfit_mm=mx,ground_mm=ground,max_path_error_mm=err))
 save('P376.json',out)

