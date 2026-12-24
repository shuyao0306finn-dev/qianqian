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

from scipy.linalg import null_space
from itertools import product
D=sets[880];X=D["X"][:313];C=D['C'][:313];L=D['L'][:313];P=D['P'][:313];E=D['E'][:313]
j,v,g=np.array(rd('P862geom')).transpose(1,0,2)
assert np.max(abs(X-np.array(rd('P862path')['X'])))<1e-7
ref=np.array(rd('P865trace')['normals'])
Q=np.array([np.vstack([np.ones(4),p[:,:2].T])for p in P])
def accel(C,dt):
 a,b=diff(C);l=np.r_[dt[0],dt];h=np.r_[dt,dt[-1]]
 sz=(len(l),)+(1,)*(C.ndim-1)
 return 2*(b/h.reshape(sz)-a/l.reshape(sz))/(l+h).reshape(sz)
def state(dt):
 F=(accel(C,dt)+[0,0,9806.65])*nom[None,:,None]*1e-6
 total=F.sum(axis=1);Z=(C[:,:,:2]*F[:,:,2:3]-C[:,:,2:3]*F[:,:,:2]).sum(axis=1)/total[:,2:3]
 b=np.column_stack((total[:,2],Z*total[:,2:3]))
 N=ref+(np.linalg.pinv(Q)@(b-(Q@ref[:,:,None])[:,:,0])[:,:,None])[:,:,0]
 bot=np.max(np.where(v>0,-N/v,-np.inf),axis=1);top=np.min(np.where(v<0,-N/v,np.inf),axis=1)
 assert np.all(bot<top+1e-7)
 w0=np.where(L>=0,-N[np.arange(len(L)),L]/v[np.arange(len(L)),L],0.)
 R=N+np.clip(w0,bot,top)[:,None]*v
 return F,total,b,N,bot,top,R
def angles(R,F,total):
 tor=[];bend=[];mu=[]
 for k,x in enumerate(X):
  p=P[k];B,H,K=mats(x);mom=np.zeros(8);bb=np.zeros(4)
  A=np.zeros((3,8));A[0,::2]=1;A[1,1::2]=1;A[2,::2]=-p[:,1];A[2,1::2]=p[:,0]
  weights=np.repeat(np.maximum(R[k],0),2)
  fxy=(np.linalg.lstsq(A*weights,np.r_[total[k,:2],np.cross(C[k],F[k]).sum(axis=0)[2]],rcond=None)[0]*weights).reshape(-1,2)
  mu.append(np.max(np.linalg.norm(fxy,axis=1)/np.maximum(R[k],.000001)))
  for u in range(4):
   h=B@hp[u]+x[:3];kn=B@H[u]@(kp[u]-hp[u])+h
   for center,gs,axis,jx in [(h,[f'hip_{u}',f'knee_{u}'],B[:,2],u),(kn,[f'knee_{u}'],B@H[u]@ka[u],u+4)]:
    mask=[gg in gs for gg in groups]
    M=(np.cross(p[u]-center,np.r_[fxy[u],R[k,u]])-np.cross(C[k,mask]-center,F[k,mask]).sum(axis=0))/1000
    mom[jx]=M@axis
    if jx<4:bb[jx]=np.linalg.norm(M-axis*mom[jx])
  tor.append(mom);bend.append(bb)
 return np.array(tor),np.array(bend),max(mu)
def metrics(dt):
 F,total,b,N,bot,top,R=state(dt)
 T,B,mu=angles(R,F,total)
 cmd=np.degrees(X[:,6:]);cmd[:,4:]-=np.degrees(T[:,4:]/2)
 acc=accel(cmd,dt);idx=np.unravel_index(abs(acc).argmax(),acc.shape)
 return dict(peakAcc=abs(acc).max(),where=[int(k)for k in idx],vel=abs(np.diff(cmd,axis=0)/dt[:,None]).max(),peakF=R.max(),deltaF=abs(np.diff(R,axis=0)).max(),torque=abs(T[:,4:]).max(),hipBend=B.max(),minF=R.min(),mu=mu,period=dt.sum(),speed=2.5/dt.sum(),minSupport=min(v['margin'] for v in assess(dt)['cases'].values())),R,T
out={}
for name in ['base','1.45_0','1.8_0','1.8_2']:
 dt=np.array(rd("P1002")[name].get('dt',np.ones(312)/80));out[name]=metrics(dt)[0]
put('P1003',out)
