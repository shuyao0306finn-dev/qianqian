from pathlib import Path
exec(next(Path(__file__).parent.glob('P319*.py')).read_text(encoding='utf8'))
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
def solve(prev,angle,guess,arr):
 x=guess.copy();x[3:5]=angle
 for it in range(20):
  p=sole(x,arr);target=coords(prev,p);target[:,2]=0
  actual=coords(x,p);res=(actual-target).ravel()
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
  v=solve(prev,np.radians(step*k)*np.array([math.cos(theta),math.sin(theta)]),prev+dx,arr)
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
def wave(i,v):
 x,p,actual,err=v
 eq=ConvexHull(np.delete(actual,i,axis=0)[:,:2]).equations
 sign=1-2*i
 def h(d):
  u=x.copy();u[10+i]=sign*np.radians(d)
  hs=[]
  for ang in [-15,0,15]:
   u[6+i]=np.radians(ang);hs.append(height(u,i,soles[i]))
  return min(hs)
 kd=brentq(lambda a:h(a)-20.15,20,64)
 out=[]
 for t in sorted(list(np.arange(31)/10)+[1.05,1.95]):
  y=x.copy();q=min(1,t/.6,(3-t)/.6);q=10*q**3-15*q**4+6*q**5
  y[10+i]=(1-q)*x[10+i]+q*sign*np.radians(kd)
  y[6+i]=(1-q)*x[6+i]+q*(np.radians(15)*math.sin(math.tau*(t-.6)/1.8)**3 if .6<=t<=2.4 else 0)
  out.append(dict(t=t,pose=y.tolist(),claw=height(y,i,full[i]),sole=height(y,i,soles[i]),**cgcheck(y,eq)))
 return out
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

data=[]
for i in [0,1]:
 for step in [.05,.025,.0125]:
  path,why=scan(np.zeros(14),math.radians(90+180*i),step,round(1/step),full)
  if not path:continue
  prev=np.zeros(14);drift=np.zeros(4);floor=[];pre=[];last=None
  for x,p,actual,err in path:
   if last is not None:drift+=np.linalg.norm((coords(x,last)-coords(prev,last))[:,:2],axis=1)
   floor.append(min(height(x,j,full[j])for j in range(4)))
   eq=ConvexHull(actual[:,:2]).equations
   pre.append(cgcheck(x,eq));last=p;prev=x
  w=wave(i,path[-1])
  for row in w:row.update(loads(np.array(row['pose']),i,actual))
  summary=dict(side=i,step=step,n=len(path),status=why,drift_mm=drift.tolist(),pre_min_full=min(q['full']for q in pre),minz=min(floor),start_wave=x.tolist(),minimum={k:min(r[k]for r in w)for k in ['nominal','conditional','full']},peak={k:float(np.max(np.abs([r[k]for r in w])))for k in ['forces_N','knee_Nm','hip_Nm','hip_bending_Nm']},min_stance_force_N=min(r['forces_N'][j]for j in range(4)if j!=i for r in w))
  data.append(dict(summary=summary,wave=w))
save('P337.json',data)

