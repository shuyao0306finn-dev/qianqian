from pathlib import Path
exec(Path("P1339.py").read_text(encoding="utf-8-sig").split("with open('P1339")[0].replace("exec(s)","saved_src=s;exec(s)"))
from P1192 import foot,tr
extra_src=Path('P1192.py').read_text(encoding='utf-8-sig').split('def change')[1].split('def solve')[0]
exec('def change'+extra_src.replace(' tilt=',' P=P.copy();P[:,int(L[k]),2]+=1.9 if k in [137,284] else 0.0\n tilt='))
pairs=[(3,744),(1,814),(7,137),(2,284),(0,261),(4,258)]
alts=.3*np.array([[i,j,0.] for i in [-2,-1,0,1,2] for j in [-2,-1,0,1,2]])
# apply common perturbation on the local three-sample segment only
s=saved_src.replace('N=len(aa);poses=np.tile(X[ii],(N,1,1))','N=len(aa);poses=trial.copy()')
exec(s)
assert "trial" in check.__code__.co_names
with open('P1342.txt','w') as f:
 for n,k in pairs:
  _,X,L,dt,P=d[n]
  q=change(np.tile(X[k-1:k+2],(len(alts),1)),np.tile(P[k-1:k+2],(len(alts),1,1)),np.repeat(alts,3,axis=0)).reshape(len(alts),3,14)
  trial=np.repeat(q,len(aa),axis=0)
  a,tip,bad,pts,C,poses=check(n,k,.5,np.tile(aa,(len(alts),1)),np.tile(bb,(len(alts),1)))
  score=a.reshape(5,4,len(alts),33).min((0,1,3))
  valid=np.flatnonzero(np.isfinite(score))
  if not len(valid):print(n,k,'no valid',file=f,flush=True);continue
  cost=np.max(abs(np.rad2deg(q[:,:,6:]-X[k-1:k+2,6:])),axis=(1,2));best=valid[(np.minimum(score[valid],.4)-.03*cost[valid]).argmax()]
  print(n,k,alts[best],score[best],len(valid),np.max(abs(np.rad2deg(q[best,:,6:]-X[k-1:k+2,6:]))),file=f,flush=True)
  np.savez('P1342_'+str(k)+'.npz',angles=alts,score=score,trial=q)


