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
def walk(order,dx,dy,angle,n,arr,roll,detail=False,steps=None):
 prev=np.zeros(14);old=np.zeros(2);path=[];peaks=[];mn=999;mx=0
 for i in list(order):
  at=np.array([roll,(1 if i in [0,3] else -1)*angle]) if i!=-1 else np.zeros(2)
  for leg in ([-1] if i==-1 else [-1,i]):
   if leg==-1 and np.linalg.norm(at-old)<1.e-8:continue
   last=0
   for j in range(1,n+1):
    f=j/n;u=(.5*smooth(2*f) if f<=.5 else .5+.5*smooth(2*f-1)) if leg==-1 and old[1]*at[1]<0 else smooth(f);delta=np.zeros((4,2))
    if leg!=-1:delta[i]=(np.array([dx,dy]) if steps is None else steps[i])*(u-last)
    last=u
    guess=prev.copy()
    if leg==-1 and j==n and i==-1:guess=np.r_[dx,dy,np.zeros(12)]
    v=solve(prev,np.radians(old+(at-old)*u),guess,arr,delta)
    if v is None:return dict(status='closure',leg=leg,frame=len(path))
    x,p,actual,err=v;prev=x.copy();y=x.copy()
    if leg!=-1:
     y[10+i]+=np.radians(12*(1 if i in [0,3]else -1)*math.sin(math.pi*f)**2)
     cg=nom@mass_centers(y,mats(y))[0]/nom.sum()
     eq=ConvexHull(np.delete(actual,i,axis=0)[:,:2]).equations
     mn=min(mn,float(min(-eq[:,:2]@cg[:2]-eq[:,2])))
    mx=max(mx,float(max(abs(np.degrees(y[8:10])))))
    path.append(dict(x=y.tolist(),leg=leg))
    if detail:
     if leg==-1:eq=ConvexHull(actual[:,:2]).equations
     path[-1].update(**cgcheck(y,eq),z=[float(height(y,k,full[k])) for k in range(4)],res=err)
     if leg!=-1:path[-1].update(**loads(y,i,actual))
   old=at
 out=dict(status='ok',order=order,roll=roll,dx=dx,dy=dy,tilt=angle,nominal=mn,hipRear=mx,hipFront=max(max(abs(np.degrees(a['x'][6:8])))for a in path),end=prev.tolist())
 if detail:out['path']=path
 return out

def run(n,dy,a,arr,order=[2,1,3,0],roll=0,detail=False):
 target=np.r_[0,dy,np.zeros(12)];steps=np.tile(target[:2],(4,1));hist=[];reverse=[];prev=target.copy()
 for j in range(1,n+1):
  v=solve(prev,np.radians([roll,a])*smooth(j/n),prev,arr,np.zeros((4,2)))
  if v is None:return dict(status='back')
  prev=v[0];reverse.append(prev)
 goal=prev.copy();p=v[1];ref=v[2]
 for it in range(12):
  r=walk(order,0,dy,a,n,arr,roll,False,steps)
  if r['status']!='ok':return dict(status='fail',it=it,hist=hist,frame=r['frame'])
  end=np.array(r['end']);err=coords(end,p)-ref;hist.append([float(abs(err).max()),r['nominal'],r['hipRear'],abs(end-goal).max()])
  if abs(end-goal).max()<.0001:break
  steps-=err[:,:2]
 out=dict(status='done',dy=dy,angle=a,n=n,steps=steps.tolist(),hist=hist,end=r['end'])
 if detail:
  r=walk(order,0,dy,a,n,arr,roll,True,steps)
  for y in list(reversed(reverse[:-1]))+[target]:
   pts=coords(y,sole(y,arr));eq=ConvexHull(pts[:,:2]).equations
   r['path'].append(dict(x=y.tolist(),leg=-1,z=[float(height(y,k,full[k]))for k in range(4)],**cgcheck(y,eq)))
  out['path']=r['path']
 return out
def audit(r):
 poses=np.array([[0.]*14]+[a['x']for a in r['path']]);n=r['n'];sh=[];drift=[];air=[];times=[]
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
out=[]
for n,dy,a in [(24,-3,.27),(32,-3,.28),(32,-3,.25),(24,-3.5,.15),(32,-3.5,.15),(32,-2.8,.32),(32,-3,.3),(32,-3.2,.22),(32,-3.5,.17),(32,-4,.05)]:
 r=run(n,dy,a,full,detail=True)
 if 'path'in r:
  audit(r);save(f'P367_{n}_{dy}_{a}.json',r)
 out.append([n,dy,a,r['status'],r.get('hist',[])[-1:],r.get('audit',{}).get('max_shift')])
 save('P367.json',out)
