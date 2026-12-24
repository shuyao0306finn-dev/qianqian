from pathlib import Path
exec(Path('P1342.py').read_text(encoding='utf-8-sig').split('with open('+"'P1342")[0])
G=np.load('P1346.npy')
with open('P1347.csv','w')as f:
 print('case,k,margin,static,bad,tip',file=f)
 for n in range(10):
  y=np.load('P1345_'+str(n)+'.npz')
  assert np.allclose(y['dt'],d[n][3]*z)
  k0=np.unravel_index(g[:,n].argmin(),g[:,n].shape)[2]+1
  k1=G[:,:,n].min((0,1,2)).argmin()+1
  for k in sorted(set([k0,k1])):
   trial=np.repeat(y['X'][None,k-1:k+2],256,axis=0)
   a,tip,bad,pts,C,poses=check(n,k,.5,np.repeat(S,16,axis=0),np.tile(S,(16,1)))
   print(n,k,np.nanmin(a),np.nanmin(a[:,3]),bad,tip,sep=',',file=f,flush=True)
