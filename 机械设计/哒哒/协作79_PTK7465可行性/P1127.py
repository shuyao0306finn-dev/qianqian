from pathlib import Path
src=Path('P1125.py').read_text(encoding='utf-8-sig')
exec(src.split("def evaluate")[0])
def evaluate(n,X,L,dt,P=None):
 data=[fk(x)for x in X];C=np.array([u[0]for u in data])
 if P is None:P=np.array([u[1]for u in data])
 F=(acc(C,dt)+[0,0,9806.65])*nom[None,:,None]*1e-6
 R=F.sum(1);M=np.cross(C,F).sum(1)
 groups=np.array([r['group'] for r in rows])
 vals=[];err=[];masks=[[groups==f'knee_{i}',np.isin(groups,[f'hip_{i}',f'knee_{i}'])] for i in range(4)]
 for k,(x,p,l)in enumerate(zip(X,P,L)):
  Q=np.vstack([np.ones(4),p[:,:2].T]);w=np.array([R[k,2],-M[k,1],M[k,0]])
  if l>=0:r=np.insert(np.linalg.solve(np.delete(Q,l,axis=1),w),l,0)
  else:
   r=np.linalg.lstsq(Q,w,rcond=None)[0]
   v=np.linalg.svd(Q)[2][-1];a=np.max(-r[v>0]/v[v>0]);b=np.min(-r[v<0]/v[v<0]);assert a<=b
   r+=v*np.clip(0,a,b)
  assert min(r)>-1e-5
  A=np.zeros((3,8));A[0,::2]=1;A[1,1::2]=1;A[2,::2]=-p[:,1];A[2,1::2]=p[:,0]
  wt=np.repeat(r,2)
  h=(np.linalg.lstsq(A*wt,np.r_[R[k,:2],M[k,2]],rcond=None)[0]*wt).reshape(4,2)
  loads=np.column_stack([h,r]);B=Rotation.from_rotvec(x[3:6]).as_matrix()
  err.append(float(np.linalg.norm(np.cross(p,loads).sum(0)-M[k])))
  for i,a in enumerate(geo['axes']):
   hip=np.array(a['hip_mm']);knee=np.array(a['knee_mm'])
   H=Rotation.from_rotvec(x[i+6]*np.array(a['hip_axis'])).as_matrix()
   c=B@hip+x[:3];j=c+B@H@(knee-hip)
   def tau(o,g):return (np.cross(p[i]-o,loads[i])-np.cross(C[k,g]-o,F[k,g]).sum(0))/1000
   t=tau(j,masks[i][0]);q=tau(c,masks[i][1])
   vals.append([r[i],np.linalg.norm(h[i])/max(1e-7,r[i]),abs(t@B@H@a['knee_axis']),abs(q@B[:,2]),np.linalg.norm(q@B[:,:2])])
 peak=np.max(vals,axis=0)
 out[n]=dict(reaction_N=peak[0],mu=peak[1],knee_Nm=peak[2],hip_Nm=peak[3],hip_bend_Nm=peak[4],residual_Nmm=max(err),stanceZ=abs(P[:,:,2][np.arange(4)[None,:]!=L[:,None]]).max())
 Path('P1127.json').write_text(json.dumps(out,indent=1))
exec(src[src.index('for side,a'):])

