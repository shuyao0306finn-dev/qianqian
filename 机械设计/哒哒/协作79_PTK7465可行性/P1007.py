from pathlib import Path
exec(Path("P1003.py").read_text(encoding="utf-8-sig").split("out={}")[0])
savedfull=full
small=[p[p[:,2]<6]for p in full]
tag=np.array(rd('P880')['tag']);target=rd('P880')['leg']
def check(n,repeat=3):
 data=np.load('P1005_'+n+'.npz')
 out=[]
 for run in range(5):
  dt=data['dt'];DA=data['da'][run];R=data['force'][run]
  legs=np.where(R.min(1)<1e-7,R.argmin(1),-1)
  legs=np.r_[legs,np.tile(legs[1:],2)]
  Y=sets[880]['X'].copy()
  Y[:,10:]+=np.vstack([DA,DA[1:],DA[1:]])
  X=Y.copy();fit=0;ground=0;low=10.;cc=[];ee=[];points=[];err=0
  for k,x in enumerate(X):
   exclude=legs[k-1] if k and legs[k-1]>=0 and legs[k]<0 else legs[k]
   ids=[i for i in range(4) if i!=exclude]
   if k>0:
    prev=X[k-1];x[:6]=prev[:6]
    for it in range(20):
     mat=sole((prev+x)/2,small)
     p=coords(x,mat)[ids];old=coords(prev,mat)[ids]
     A=coords(x,sole(x,small))[ids]
     v=np.linalg.lstsq(np.stack([np.ones(len(ids)),A[:,1]-x[1],x[0]-A[:,0]],axis=1),-A[:,2],rcond=None)[0]
     T=p-x[:3];res=old[:,:2]-p[:,:2]-T[:,2:3]*[v[2],-v[1]]
     J=np.zeros((len(ids),2,3));J[:,:,:2]=np.eye(2);J[:,:,2]=T[:,[1,0]]*[-1,1]
     w=np.linalg.lstsq(J.reshape(-1,3),res.ravel(),rcond=None)[0]
     x[:3]+=np.r_[w[:2],v[0]]
     x[3:6]=(Rotation.from_rotvec(np.r_[v[1:],w[2]])*Rotation.from_rotvec(x[3:6])).as_rotvec()
     if max(abs(np.r_[v,w]))<1e-9:break
    fit=max(fit,float(np.linalg.norm((coords(x,mat)[ids]-old)[:,:2],axis=1).max()))
   p=coords(x,sole(x,small));err=max(err,float(abs(p-coords(x,sole(x,full))).max()))
   ground=max(ground,float(abs(p[ids,2]).max()))
   if tag[k]=='move':low=min(low,float(p[target[k],2]))
   eq=ConvexHull(p[[j for j in range(4)if j!=legs[k]],:2]).equations
   ee.append(np.vstack([eq,eq[:1]])[:4]);cc.append(mass_centers(x,mats(x))[0]);points.append(p)
  dx=dict(C=np.array(cc),E=np.array(ee),L=legs,X=X,P=np.array(points))
  d=evalpath(dx,dt)
  d.update(advance=-X[-1,1]+X[0,1],side=X[-1,0]-X[0,0],fit=fit,floorError=ground,lowest=low,soleError=err)
  out.append(d)
  np.savez_compressed(f'P1007_{n}_{run}.npz',**dx,dt=dt)
  put('P1007_'+n,out)
 return out
if __name__=="__main__":
 check("1.8_0_4140")
 check("base")
