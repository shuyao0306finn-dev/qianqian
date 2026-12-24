from pathlib import Path
exec(Path('P1342.py').read_text(encoding='utf-8-sig').split('with open('+"'P1342")[0])
with open('P1344.csv','w')as f:
 print('case,sample,roll,pitch,margin,static_mm_equiv,bad,swing_z',file=f)
 for n,k in pairs:
  _,X,L,dt,P=d[n]
  obj=np.load('P1342_'+str(k)+'.npz');q=obj['trial'];score=obj['score']
  cost=np.max(abs(np.rad2deg(q[:,:,6:]-X[k-1:k+2,6:])),axis=(1,2))
  valid=np.flatnonzero(np.isfinite(score))
  for best in valid[np.argsort(-(np.minimum(score[valid],.4)-.03*cost[valid]))][:4]:
   trial=np.repeat(q[best][None],256,axis=0)
   a,tip,bad,pts,C,poses=check(n,k,.5,np.repeat(S,16,axis=0),np.tile(S,(16,1)))
   print(n,k,*alts[best,:2],np.nanmin(a),np.nanmin(a[:,3]),bad,tip,sep=',',file=f,flush=True)
   if bad==0 and np.min(a)>.1:break
