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
def solve(prev,angle,guess,arr,delta):
 x=guess.copy();x[3:5]=angle
 for it in range(50):
  p=sole(x,arr);mid=sole((prev+x)/2,arr);target=coords(prev,mid);target[:,2]=0;target[:,:2]+=delta
  actual=coords(x,p);rr=coords(x,mid)-target;rr[:,2]=actual[:,2];res=rr.ravel()
  if max(abs(res))<1.e-7:break
  B,H,K=mats(x)
  J=np.zeros((4,3,14));J[:,:,:3]=np.eye(3)
  q=x.copy();q[5]+=1e-7;J[:,:,5]=(coords(q,p)-actual)*1.e7
  for j in range(4):
   J[j,:,6+j]=np.cross(B[:,2],actual[j]-x[:3]-B@hp[j])
   J[j,:,10+j]=np.cross(B@H[j]@ka[j],actual[j]-x[:3]-B@(H[j]@(kp[j]-hp[j])+hp[j]))
  try:dx=np.linalg.solve(J.reshape((12,14))[:,free],-res)
  except np.linalg.LinAlgError:return None
  x[free]+=dx
  if abs(x[:3]).max()>40 or abs(x[3:]).max()>1.4:return None
 else:return None
 return x,p,actual,float(max(abs(res)))
def scan(start,theta,step,stop,arr):
 prev=start.copy();dx=prev*0;path=[]
 for k in range(1,stop+1):
  v=solve(prev,np.radians(step*k)*np.array([math.cos(theta),math.sin(theta)]),prev+dx,arr,np.zeros((4,2)))
  if v is None:return path,'closure'
  x,p,actual,err=v
  if any(a<l-1e-8 or a>h+1e-8 for a,(l,h)in zip(x,bounds)):return path,'limit'+str(next(j for j,(a,(l,h))in enumerate(zip(x,bounds))if a<l-1e-8 or a>h+1e-8))
  dx=x-prev;prev=x
  path.append((x,p,actual,err))
 return path,'end'
def score(v):
 x,p,actual,err=v;ms=mats(x);cg=nom@mass_centers(x,ms)[0]/nom.sum()
 return [float(min(-eq[:,:2]@cg[:2]-eq[:,2]))for i in range(4)for eq in [ConvexHull(np.delete(actual,i,axis=0)[:,:2]).equations]]

def height(x,i,ps):
 B,H,K=mats(x)
 return (ps@((B@H[i]@K[i])[2])).min()+(B@(hp[i]+H[i]@(kp[i]-hp[i]-K[i]@kp[i])))[2]+x[2]
def cgcheck(x,eq):
 cc,cs=mass_centers(x,mats(x));c=nom@cc/nom.sum()
 a=np.maximum.reduceat((cs[:,:2]-corners[:,:2])@eq[:,:2].T,starts,axis=0);t=nom@a/nom.sum()
 for _ in range(10):
  w=np.where(a>t,hi[:,None],lo[:,None]);t=(w*a).sum(axis=0)/w.sum(axis=0)
 b=-eq[:,2]-t
 return dict(nominal=float(min(-eq[:,:2]@c[:2]-eq[:,2])),full=float(min(margins(x,eq,True))),conditional=float(min(b-eq[:,:2]@np.array(ledger['current_nominal_cg_mm'][:2]))))
def loads(x,i,actual):
 ids=[j for j in range(4) if j!=i]
 B,H,K=ms=mats(x);cc=mass_centers(x,ms)[0];cg=nom@cc/nom.sum();w=nom*.00980665
 forces=np.zeros(4);forces[ids]=np.linalg.solve(np.vstack([np.ones(3),actual[ids,:2].T]),np.r_[1,cg[:2]]*w.sum())
 knee=[];hip=[];bend=[]
 for j in range(4):
  h=B@hp[j]+x[:3];k=B@(hp[j]+H[j]@(kp[j]-hp[j]))+x[:3]
  def moment(center,mask):
   return np.cross((actual[j]-center)*forces[j]-w[mask]@(cc[mask]-center),[0,0,1])/1000
  m=moment(k,[g==f'knee_{j}'for g in groups]);knee.append(float(m@(B@H[j]@ka[j])))
  m=moment(h,[g in (f'hip_{j}',f'knee_{j}') for g in groups]);hip.append(float(m@B[:,2]));bend.append(float(np.linalg.norm(m-hip[-1]*B[:,2])))
 return dict(forces_N=forces.tolist(),knee_Nm=knee,hip_Nm=hip,hip_bending_Nm=bend)

def smooth(t):return t**3*(10-15*t+6*t*t)

exec((folder/'P385.py').read_text(encoding='utf-8-sig').split('"""')[1])
d=json.loads((folder/'P381.json').read_text(encoding='utf8'))

D=json.loads((folder/'P409.json').read_text()); W=json.loads((folder/'P367_32_-3_0.25.json').read_text())
def runbench(X,leg,fps,walk=False):
 C=np.array([mass_centers(x,mats(x))[0] for x in X]);n=len(X)
 if walk:acc=np.diff(np.concatenate([C[-2:-1]+[0,dy,0],C,C[1:2]-[0,dy,0]]),n=2,axis=0)*fps**2
 else:acc=np.diff(np.vstack([C[:1],C,C[-1:]]),n=2,axis=0)*fps**2
 F=(acc+[0,0,9806.65])*nom[None,:,None]*1e-6
 total=F.sum(axis=1);Q=(C[:,:,:2]*F[:,:,2:3]-C[:,:,2:3]*F[:,:,:2]).sum(axis=1)/total[:,2:3]
 normals=[];budget=[];margins=[];normal=[];peak=[];fric=[];joint=[];bend=[];cent=[];air=[]
 for k,x in enumerate(X):
  i=leg[k];ids=[u for u in range(4)if u!=i];p=coords(x,sole(x,full))
  E=ConvexHull(p[ids,:2]).equations;L=-E[:,:2]@Q[k]-E[:,2]
  margins.append(float(min(L)));cent.append(np.linalg.norm(Q[k]-nom@C[k,:,:2]/nom.sum()))
  b=np.r_[1,Q[k]]*total[k,2];V=np.vstack([np.ones(len(ids)),p[ids,:2].T])
  R=np.zeros((4,3))
  if i!=-1:R[ids,2]=np.linalg.solve(V,b)
  else:
   dist=-p[:,:2]@E[:,:2].T-E[:,2];u=total[k,2]*L/dist.sum(axis=0);e=u.argmin()
   R[:,2]=u[e];pair=np.where(dist[:,e]<1e-6)[0];R[pair,2]+=np.linalg.lstsq(V[:,pair],b-V@R[:,2],rcond=None)[0]
  if i==-1:
   prev=leg[k-1] if k else -1
   # smoothly approach the neighboring three-point distribution in the last twelve samples
   base=R[:,2].copy()
   for direction in [-1,1]:
    for dk in range(1,14):
     at=k+dk*direction
     if not 0<=at<n:break
     if leg[at]<0:continue
     omit=leg[at];keep=[j for j in range(4) if j!=omit]
     r3=np.zeros(4);r3[keep]=np.linalg.solve(V[:,keep],b)
     w=smooth((dk-1)/12)
     R[:,2]+=(1-w)*(r3-base)
     break
  normal.append(min(R[ids,2]) if i>=0 else 999.)
  assert R[:,2].min()>-1e-6;peak.append(max(R[:,2]))
  A=np.zeros((3,2*len(ids)));A[0,::2]=1;A[1,1::2]=1;A[2,::2]=-p[ids,1];A[2,1::2]=p[ids,0]
  weights=np.repeat(np.maximum(R[ids,2],0),2)
  R[ids,:2]=(np.linalg.lstsq(A*weights,np.r_[total[k,:2],np.cross(C[k],F[k]).sum(axis=0)[2]],rcond=None)[0]*weights).reshape(-1,2)
  assert max(abs(V@R[ids,2]-b))<1e-5
  normals.append(R[:,2].tolist())
  if i>=0:
   _,cs=mass_centers(x,mats(x));tmp=cgcheck(x,E)
   budget.append(tmp['conditional']-cent[-1]-3)
  fric.append(max(np.linalg.norm(R[ids,:2],axis=1)/np.maximum(R[ids,2],.000001)))
  B,H,K=mats(x);mom=np.zeros(8);bb=np.zeros(4)
  for u in range(4):
   h=B@hp[u]+x[:3];kn=B@H[u]@(kp[u]-hp[u])+h
   for center,gs,axis,j in [(h,[f'hip_{u}',f'knee_{u}'],B[:,2],u),(kn,[f'knee_{u}'],B@H[u]@ka[u],u+4)]:
    mask=[g in gs for g in groups]
    M=(np.cross(p[u]-center,R[u])-np.cross(C[k,mask]-center,F[k,mask]).sum(axis=0))/1000
    mom[j]=M@axis
    if j<4:bb[j]=np.linalg.norm(M-axis*mom[j])
  joint.append(mom);bend.append(bb)
 return dict(allowed_mm=min(budget or [0]),peak_step_N=float(abs(np.diff(normals,axis=0)).max()),normals=normals if fps==90 else [],fps=fps,sec=(n-1)/fps,mm_s=dy*fps/(n-1)if walk else 0,margin=min(margins),cg_shift=max(cent),min_N=min(normal),max_N=max(peak),mu=max(fric) if min(normal)>0 else None,deg_s=np.max(abs(np.diff(np.degrees(X[:,6:]),axis=0)),axis=0).tolist() if fps==1 else (fps*np.max(abs(np.diff(np.degrees(X[:,6:]),axis=0)),axis=0)).tolist(),Nm=np.max(abs(np.array(joint)),axis=0).tolist(),rms_Nm=np.sqrt(np.mean(np.array(joint)**2,axis=0)).tolist(),bend_Nm=np.max(bend,axis=0).tolist())

def phases(r):
 X=np.array(r['X']);leg=r['leg'].copy()
 for pos in [160,64]:
  leg[pos]=-1;leg[pos:pos]=[-1]*12
  X=np.insert(X,pos,[X[pos]]*12,axis=0)
 return X,leg
def audit(r):
 poses=np.array(r['X']);n=r['n'];sh=[];drift=[];air=[];times=[]
 for k,q in enumerate(r['path']):
  x=poses[k];y=poses[k+1];p=sole(x,full);pp=sole(y,full)
  use=[i for i in range(4)if i!=q['leg']]
  shifts=[np.linalg.norm((coords(x,u)-coords(y,u))[use,:2],axis=1)for u in [p,pp]]
  sh.append(float(max(np.max(v)for v in shifts)))
  drift.append(float(np.max((shifts[0]+shifts[1])/2)))
  if q['leg']!=-1 and k%n==n//2-1:air.append(q['z'][q['leg']])
  times.append(float(min(height((x+y)/2,j,full[j])for j in range(4))))
 r['audit']=dict(max_shift=max(sh),sum_shift=sum(drift),middle_floor=min(times),minimum_z=min(min(q['z'])for q in r['path']),swing_heights=air,maximum_jump=np.max(abs(np.diff(poses,axis=0)),axis=0).tolist(),worst={k:min(q[k]for q in r['path'])for k in ['nominal','conditional','full']},max_knee=max(abs(t)for q in r['path']if q['leg']!=-1 for t in q['knee_Nm']))
 return r

r=json.loads((folder/'P436_2.json').read_text())
X,leg=phases(r);dy=4.5
save('P438.json',dict(check=audit(r)['audit'],bench=[runbench(X,leg,s,True)for s in [60,75,90,105,120]],X=X.tolist(),leg=leg))
