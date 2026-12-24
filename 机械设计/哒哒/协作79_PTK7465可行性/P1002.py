from pathlib import Path
import numpy as np,json,math
def rd(n):return json.loads(Path(n+'.json').read_text(encoding='utf8'))
def put(n,d):Path(n+'.json').write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf8')
code=next(Path('.').glob('P347*.py')).read_text(encoding='utf-8-sig').split('def margins')[0].replace('P345_同版质量轴线足面输入','P998').replace('P346_当前装配质量与静载结果','P999')
exec(code)
src=Path("P438.py").read_text(encoding="utf-8-sig")
exec(src[src.index('def thin'):src.index('free=np')])
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
sets={i:dict(np.load('P1000_%d.npz'%i))for i in range(880,886)}
def diff(C):
 p=np.diff(C,axis=0)
 return np.concatenate([np.zeros_like(p[:1]),p]),np.concatenate([p,np.zeros_like(p[:1])])
def evalpath(data,times,weights=nom):
 C,E,L=[data[k]for k in ('C','E','L')]
 dt=np.tile(times,3)
 l=np.r_[dt[0],dt];h=np.r_[dt,dt[-1]]
 a,b=diff(C)
 acc=2*((b/h[:,None,None])-(a/l[:,None,None]))/(h+l)[:,None,None]
 F=(acc+[0,0,9806.65])*weights[None,:,None]*1e-6
 T=F.sum(1);Q=(C[:,:,:2]*F[:,:,2:3]-C[:,:,2:3]*F[:,:,:2]).sum(1)/T[:,2:3]
 slack=-np.einsum('ijk,ik->ij',E[:,:,:2],Q)-E[:,:,2]
 k=int(np.argmin(slack.min(1)))
 return dict(margin=slack.min(),frame=k+1,leg=int(L[k]),minN=T[:,2].min(),peakN=T[:,2].max(),horizontal_min_mu=np.max(np.linalg.norm(T[:,:2],axis=1)/T[:,2]))
def assess(times):
 X=sets[880]['X'];x=np.degrees(X[:,6:]);dt=np.tile(times,3)
 vel=np.diff(x,axis=0)/dt[:,None]
 acc=np.diff(vel,axis=0)*2/(dt[1:]+dt[:-1])[:,None]
 return dict(seconds=times.sum(),speed=2.5/times.sum(),peakVel=abs(vel).max(),peakAcc=abs(acc).max(),minDt=min(times),maxDt=max(times),cases={i:evalpath(data,times)for i,data in sets.items()})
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
  a=-np.einsum('ijm,ikm->ijk',E[:,:,:2],C[:,:,:2])-E[:,:,2:3]-margin
  b=E[:,:,:2,None]*C[:,None,:,2][:,:,None,:]
  def coeff(F):
   return (a*F[:,None,:,2]+np.einsum('ijmk,ikm->ijk',b,F[:,:,:2]))@nom
  add(-coeff(L)*6400,-coeff(R)*6400,(a@nom)*9806.65)
 X=np.degrees(sets[880]['X'][:,6:]);l,h=diff(X)
 for sign in (-1,1):
  add(sign*(-.75*l+.25*h)*6400,sign*(.75*h-.25*l)*6400,cap)
  add(np.full(312,sign),np.full(312,-sign),step)
 speed=abs(np.diff(X,axis=0))[:312].max(1)*80
 maxv=np.minimum(maxscale**2,(100/np.maximum(speed,1e-6))**2)
 result=linprog(-np.ones(312),A_ub=coo_matrix((vals,(ii,jj)),shape=(len(rhs),312)).tocsr(),b_ub=rhs,bounds=list(zip(np.full(312,.45),maxv)),method='highs')
 if not result.success:raise ValueError(result.message)
 return result.x
from scipy.ndimage import gaussian_filter1d
out={'base':assess(np.ones(312)/80)}
for sc in [1.45,1.8,2.1]:
 vel=opt(sc,3.16,4200)
 for smooth0 in [0,2,4]:
  val=gaussian_filter1d(vel,smooth0,mode="wrap")if smooth0 else vel
  dt=1/(80*np.sqrt(val))
  name=str(sc)+'_'+str(smooth0)
  out[name]=assess(dt);out[name]['dt']=dt.tolist()
put('P1002',out)
