from pathlib import Path
def use(n):return Path(f'P{n}.py').read_text(encoding='utf-8-sig')
exec(use(1005).split('if __name__')[0])
def geom(x,p):
 B,H,K=mats(x)
 r=np.array([B@H[i]@ka[i] for i in range(4)])
 k=np.array([B@(H[i]@(kp[i]-hp[i])+hp[i])+x[:3] for i in range(4)])
 return np.cross(r,p-k)[:,2]*.001
Z=np.array([geom(x,p) for x,p in zip(X,P)])
Y=X.copy()
small=[p[p[:,2]<6] for p in full]
src=src[src.index('free=np'):src.index('def scan')]
exec(src.replace('target[:,2]=0','target[:,2]=height').replace('rr[:,2]=actual[:,2]','rr[:,2]=actual[:,2]-height').replace('arr,delta):','arr,delta,height):'))
def warp(factor):
 path=[Y[0]];res=0;worst=0
 for i in range(1,313):
  a,b=Y[i-1],Y[i]
  mid=sole((a+b)*.5,small)
  delta=(coords(b,mid)-coords(a,mid))[:,:2]
  delta[np.arange(4)!=L[i]]=0
  hh=P[i,:,2].copy()
  guess=path[-1]+b-a
  sol=solve(path[-1],b[3:5]*factor,guess,small,delta,hh)
  if sol is None:raise ValueError(str(i))
  x,p,w,e=sol
  res=max(res,e);worst=max(worst,abs(w-coords(x,sole(x,full))).max())
  path.append(x)
 return np.array(path),res,worst
def apply(x):
 global X,C,P,E,j,v,g,Q
 X=x
 P=np.array([coords(a,sole(a,full))for a in X])
 C=np.array([mass_centers(a,mats(a))[0]for a in X])
 E=[]
 for p,k in zip(P,L):
  eq=ConvexHull(p[np.arange(4)!=k,:2]).equations
  E.append(np.vstack([eq,eq[:1]])[:4])
 E=np.array(E)
 Q=np.array([np.vstack([np.ones(4),p[:,:2].T])for p in P])
 v=np.array([null_space(a).ravel()for a in Q])
 g=P[:,:,2]*.001
 j=np.array([geom(x,p) for x,p in zip(X,P)])
dt=np.load('P1013_v.npz')['dt']
r={'J':[j[0].tolist(),Z[0].tolist(),float(abs(j-Z).max()),float(abs(j+Z).max())]}
for f in [1,1.08,1.16,1.23,1.35]:
 x,e,w=warp(f);a=dict(end=(x[-1]-Y[-1]).tolist(),maxmiss=e,wrong=w,peak=np.degrees(abs(x[:,6:]).max(0)).tolist())
 saved=P.copy();apply(x)
 try:
  met,res,tr=calc(dt)
  a.update(metric=met,forces=res)
 except AssertionError: a['feasible']=False
 P=saved
 r[f]=a
 put('P1030',r)
