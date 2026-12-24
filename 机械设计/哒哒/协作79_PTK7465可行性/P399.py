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

d=json.loads((folder/'P393.json').read_text())
out=[]
mode=.5
for step,ff in [(0,0),(.2,0),(.5,0),(.2,.2),(.5,.2)]:
 for cycle in [0,7]:
  prev=np.zeros(14);az=np.zeros(8);mx=0;ground=0;mn=999;peak=0;gaps=[];high=[];landing=None
  frames=d['clips'][cycle]['frames']
  last=max(k for k,j in enumerate(frames) if d['legs'][j]>=0)+1
  for k,j in enumerate(frames):
   q=dict(x=d['poses'][j],leg=d['legs'][j] if k!=last else cycle//7)
   ids=[i for i in range(4) if i!=q['leg']]
   x=prev.copy();dst=np.array(q['x'][6:])
   diff=dst-az
   cmd=dst+np.sign(diff)*np.radians(ff/2)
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
   pp=coords(x,sole(x,full));eq=ConvexHull(pp[ids,:2]).equations
   cg=nom@mass_centers(x,mats(x))[0]/nom.sum()
   mn=min(mn,float(min(-eq[:,:2]@cg[:2]-eq[:,2])))

   if k==last:landing=pp[q['leg'],2]
   elif q['leg']>=0:
    gaps.append(pp[q['leg'],2])
    if abs(np.degrees(dst[4+q['leg']]))>52.9:high.append(gaps[-1])
   prev=x
  out.append(dict(clip=cycle,width=step,ff=ff,min_swing=min(gaps),high=min(high),landing=landing,min_margin=mn,ground=ground,fit=mx,drift=prev[:2].tolist()))
  save('P399.json',out)
