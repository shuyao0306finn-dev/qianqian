from P1216 import *
def rollout(X,L,mode):
 B,H,K=mats(X);R=B[:,None]@H@K
 # Recover material points from local sole geometry, then discard programmed XY and yaw increments.
 P,A,_=contact(X);mid=(X[1:]+X[:-1])/2;_,Q,_=contact(mid)
 p0=foot(X[:-1],Q);p1=foot(X[1:],Q)
 o=X[:,:2];Y=X.copy();q=0;z=np.zeros(2);slips=[];turn=[]
 for j in range(1,len(L)):
  leg=L[j] if L[j]>=0 or mode==0 else L[j-1]
  idx=np.arange(4)!=leg
  u=p0[j-1,idx,:2];v=p1[j-1,idx,:2]
  a=u-u.mean(0);b=v-v.mean(0)
  da=np.arctan2((b[:,0]*a[:,1]-b[:,1]*a[:,0]).sum(),(a*b).sum())
  def rot(theta):return np.array([[np.cos(theta),-np.sin(theta)],[np.sin(theta),np.cos(theta)]])
  w=u.mean(0)-rot(da)@v.mean(0)
  slips.append(np.linalg.norm(v@rot(da).T+w-u,axis=1).max());turn.append(da)
  z+=rot(q)@w;q+=da
  Y[j,:2]=rot(q)@o[j]+z
  Y[j,3:6]=(Rotation.from_rotvec([0,0,q])*Rotation.from_matrix(B[j])).as_rotvec()
 return Y,[float(Y[0,1]-Y[-1,1]),float(Y[-1,0]-Y[0,0]),float(np.degrees(q)),float(np.max(slips)),float(sum(slips))]
if __name__=='__main__':
 res={}
 for f in sorted(Path.cwd().glob('P1220_*_1.npz')):
  for key in [f.stem.replace('P1220','P1197')[:-2],f.stem]:
   d=np.load(key+'.npz');X,L,dt=d['X'],d['L'],d['dt'];Y,rec=rollout(X,L,int('1047' in key))
   res[key]=rec
   Path('P1226.json').write_text(json.dumps(res))
   np.savez_compressed('P1226_'+key+'.npz',X=Y,L=L,dt=dt)
