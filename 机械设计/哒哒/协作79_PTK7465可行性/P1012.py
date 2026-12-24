from pathlib import Path
exec(Path('P1003.py').read_text(encoding='utf-8-sig').split('out={}')[0])
def robust(data):
 dt=np.tile(data['dt'],3)
 c,e=data["C"],data['E']
 acc=accel(c,dt)+[0,0,9806.65]
 V=(-np.einsum('ijm,ikm->ijk',e[:,:,:2],c[:,:,:2])-e[:,:,2:3])*acc[:,None,:,2]+np.einsum('ijm,ikm->ijk',e[:,:,:2],acc[:,:,:2])*c[:,None,:,2]
 F=acc[:,None,:,2]
 m=V@nom/(F@nom)
 def f(ll,hh):
  result=m.copy()
  for _ in range(6):
   mass=np.where(V-F*result[:,:,None]>0,ll,hh)
   result=(V*mass).sum(2)/(F*mass).sum(2)
  k,i=np.unravel_index(result.argmin(),result.shape)
  return result[k,i],k+1,mass[k,i,:],i
 def minout(ll,hh):return float(f(ll,hh)[0])
 mm,k,w,i=f(lo,hi)
 change=(V[k-1,i]-m[k-1,i]*F[k-1,0])*(w-nom)/(F[k-1,0]@w)
 test={}
 for key in ['E02','P300','P278','S71','E16','Unrouted','P20_PTK','P316','P289','P340','HW_11']:
  mask=np.array([r['name'].startswith(key)for r in rows])
  test[key]=minout(np.where(mask,lo,nom),np.where(mask,hi,nom))
 return dict(worst=float(mm),frame=int(k),baseline=float(m.min()),tol_5pct=minout(nom*.95,nom*1.05),tol_2pct=minout(nom*.98,nom*1.02),sensitivity=test,contributions={rows[j]['name']:float(change[j])for j in np.argsort(change)[:7]},all_low=float(evalpath(data,data['dt'],lo)['margin']),all_high=float(evalpath(data,data['dt'],hi)['margin']))

from scipy.optimize import linprog
from scipy.sparse import coo_matrix
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
sets.update({900+i:dict(np.load(f'P1007_1.8_0_4140_{i}.npz'))for i in range(5)})
def opt(maxscale,margin,cap=4250,step=.085):
 vals=[];ii=[];jj=[];rhs=[]
 def add(a,b,z):
  a,b,z=np.broadcast_arrays(a,b,z)
  k=np.indices(a.shape)[0].flatten()
  mask=(abs(a.ravel())+abs(b.ravel()))*maxscale**2>z.ravel()
  k=k[mask];idx=len(rhs)+np.arange(len(k))
  ii.extend([*idx,*idx]);jj.extend([*((k-1)%312),*(k%312)]);vals.extend([*a.ravel()[mask],*b.ravel()[mask]]);rhs.extend(z.ravel()[mask])
 for d in sets.values():
  C,E=d['C'],d['E'];l,h=diff(C)
  L=-l*.75+h*.25;R=h*.75-l*.25
  a=-np.einsum('ijm,ikm->ijk',E[:,:,:2],C[:,:,:2])-E[:,:,2:3]
  b=E[:,:,:2,None]*C[:,None,:,2][:,:,None,:]
  for threshold,low,high in [(margin,lo,hi),(3.07,.95*nom,1.05*nom)]:
   aa=a-threshold
   def coeff(F):return (aa*F[:,None,:,2]+np.einsum('ijmk,ikm->ijk',b,F[:,:,:2]))*6400
   left,right=coeff(L),coeff(R)
   for u in (0,1.3):
    w=np.where(aa*9806.65+u*(left+right)<0,high,low)
    add(-(w*left).sum(2),-(w*right).sum(2),(w*aa).sum(2)*9806.65)
 X=np.degrees(sets[880]['X'][:,6:]);l,h=diff(X)
 for sign in (-1,1):
  add(sign*(-.75*l+.25*h)*6400,sign*(.75*h-.25*l)*6400,cap)
  add(np.full(312,sign),np.full(312,-sign),step)
 speed=abs(np.diff(X,axis=0))[:312].max(1)*80
 maxv=np.minimum(maxscale**2,(100/np.maximum(speed,1e-6))**2)
 result=linprog(-np.ones(312),A_ub=coo_matrix((vals,(ii,jj)),shape=(len(rhs),312)).tocsr(),b_ub=rhs,bounds=list(zip(np.full(312,.025),maxv)),method='highs')
 if not result.success:raise ValueError(result.message)
 return result.x

def reduce(dt):
 for it in range(12):
  F,total,b,N,bot,top,R=state(dt);T,B,mu=angles(R,F,total)
  cmd=np.degrees(X[:,6:]);cmd[:,4:]-=np.degrees(T[:,4:]/2)
  pk=abs(accel(cmd,dt)).max(1);peak=pk.max()
  if peak<4000:break
  a=np.sqrt(np.clip(pk/3800,1,2))
  slow=maximum_filter1d(np.maximum(a[1:],a[:-1]),3,mode='wrap')
  dt*=np.maximum(slow**.81,gaussian_filter1d(slow,2,mode='wrap'))
 return dt
r={}
for margin in [.15,.1,.05,0,-.15]:
 try:
  vel=opt(1.8,margin,4000,.09)
  dt=reduce(1/(80*np.sqrt(vel)))
  met,R,T=metrics(dt)
  samp=[]
  for i in [*range(881,886),*range(900,905)]:
   info=robust(dict(sets[i],dt=dt))
   samp.append([info[k]for k in ['worst','tol_5pct','baseline']])
  r[str(margin)]=dict(dt=dt.tolist(),metric=met,worst=np.min(samp,axis=0).tolist(),rows=samp)
 except ValueError as e:r[str(margin)]=str(e)
 put('P1012',r)
