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

from scipy.optimize import linprog
D=json.loads((folder/'P409.json').read_text());W=json.loads((folder/'P367_32_-3_0.25.json').read_text())
g=.00980665
def contacts(x,leg):
 p=coords(x,sole(x,full));eq=ConvexHull(p[[j for j in range(4)if j!=leg],:2]).equations
 return p,eq
def center(paths):
 A=[];b=[];worst=999
 for x,i in paths:
  if i<0:continue
  p,eq=contacts(x,i);cc,cs=mass_centers(x,mats(x))
  a=np.maximum.reduceat((cs[:,:2]-corners[:,:2])@eq[:,:2].T,starts,axis=0);t=nom@a/nom.sum()
  for _ in range(18):
   w=np.where(a>t,hi[:,None],lo[:,None]);t=(w*a).sum(axis=0)/w.sum(axis=0)
  A.extend(eq[:,:2]);b.extend(-eq[:,2]-t)
  worst=min(worst,float(min(margins(x,eq,True))))
 A=np.array(A);b=np.array(b);c=np.array(ledger['current_nominal_cg_mm'][:2])
 sol=linprog([0,0,-1],A_ub=np.c_[A,np.ones(len(b))],b_ub=b,bounds=[(None,None)]*3,method='highs')
 return dict(full=worst,now=c.tolist(),margin=min(b-A@c),best=sol.x.tolist(),shift_if_battery_only=((sol.x[:2]-c)*nom.sum()/115).tolist())
def four(x):
 p,E=contacts(x,-1);B,H,K=ms=mats(x);cc,cs=mass_centers(x,ms)
 R=-p[:,:2]@E[:,:2].T-E[:,2]
 G=-cs[:,:2]@E[:,:2].T-E[:,2]
 l=np.minimum.reduceat(G,starts,axis=0);u=np.maximum.reduceat(G,starts,axis=0)
 Mmin=(np.minimum(lo[:,None]*l,hi[:,None]*l)).sum(axis=0)*g
 Mmax=(np.maximum(lo[:,None]*u,hi[:,None]*u)).sum(axis=0)*g
 floor=float(min(Mmin/R.sum(axis=0)))
 # nominal max-min force balance
 cg=nom@cc/nom.sum()
 L=(-E[:,:2]@cg[:2]-E[:,2])*nom.sum()*g
 edge=int(np.argmin(L/R.sum(axis=0)));f=L[edge]/R[:,edge].sum()
 pair=np.where(R[:,edge]<1e-6)[0];r=np.full(4,f)
 Q=np.vstack([np.ones(4),p[:,:2].T]);r[pair]+=np.linalg.lstsq(Q[:,pair],np.r_[1,cg[:2]]*nom.sum()*g-Q@r,rcond=None)[0]
 assert max(abs(Q@r-np.r_[1,cg[:2]]*nom.sum()*g))<1e-6
 vals=[]
 for j in range(4):
  rr=R[j]>1e-7;ceiling=min(Mmax[rr]/R[j,rr])
  h=B@hp[j]+x[:3];kn=B@H[j]@(kp[j]-hp[j])+h
  row=dict(nominal_N=r[j],cap_N=ceiling)
  for pivot,gs,axis,name in [(kn,[f'knee_{j}'],B@H[j]@ka[j],'knee'),(h,[f'hip_{j}',f'knee_{j}'],B[:,2],'hip')]:
   mask=np.isin(groups,gs);m=np.cross((p[j]-pivot)*r[j]-g*nom[mask]@(cc[mask]-pivot),[0,0,1])/1000
   row[name]=abs(m@axis)if name=='knee' else np.linalg.norm(m-axis*(m@axis))
   arm=np.cross(p[j]-pivot,[0,0,1]);own=np.cross(cs-pivot,[0,0,1])
   if name=='knee':arm=abs(arm@axis);own=abs(own@axis)
   else:arm=np.linalg.norm(arm);own=np.linalg.norm(own,axis=1)
   row[name+'_upper']=(ceiling*arm+g*hi[mask]@np.maximum.reduceat(own,starts)[mask])/1000
  vals.append(row)
 return dict(floor_N=floor,full=min(margins(x,E,True)),loads=vals)
ds=[(np.array(q),i) for q,i in zip(D['poses'],D['legs'])];walk=[(np.array(v['x']),v['leg'])for v in W['path']]
result=dict(wave=center(ds),walk=center(walk),both=center(ds+walk))
for j in [1,5,8,9]:
 ids=sorted(set(D['clips'][j]['frames']));sample=[four(ds[i][0]) for i in ids];loads=[a for t in sample for a in t['loads']]
 result[str(j)]=dict(floor=min(t['floor_N']for t in sample),full=min(t['full']for t in sample),min_nom=min(v['nominal_N']for v in loads),peak={k:max(v[k]for v in loads)for k in loads[0]},frames=ids,values=sample)
save('P410.json',result)

