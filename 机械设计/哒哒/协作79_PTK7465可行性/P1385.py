from pathlib import Path
exec(Path('P1342.py').read_text(encoding='utf-8-sig').split('with open('+"'P1342")[0])

with open('P1385.csv','w')as f:
 print('case,k,margin,static,bad,tip',file=f)
 for n in [1,3,6,8]:
  y=np.load('P1384_'+str(n)+'.npz')
  z=y['dt']/d[n][3]
  k0=np.unravel_index(g[:,n].argmin(),g[:,n].shape)[2]+1
  k1=[764,231,761,810,853,764,855,137,810,853][n]
  G=np.load('P1376.npy');j=G[:,:,n].min((0,1,2)).argmin()+1
  for k in range(int(np.flatnonzero(y["L"]==1)[0]+624),int(np.flatnonzero(y["L"]==1)[0]+626)):
   trial=np.repeat(y['X'][None,k-1:k+2],256,axis=0)
   a,tip,bad,pts,C,poses=check(n,k,.5,np.repeat(S,16,axis=0),np.tile(S,(16,1)))
   print(n,k,np.nanmin(a),np.nanmin(a[:,3]),bad,tip,sep=',',file=f,flush=True)










