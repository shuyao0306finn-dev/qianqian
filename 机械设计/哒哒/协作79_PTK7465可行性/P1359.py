from pathlib import Path
exec(Path('P1356.py').read_text(encoding='utf-8-sig').split("if __name__")[0])
with open('P1359.txt','w')as f:
 for n in range(10):
  o=np.load('P1345_'+str(n)+'.npz')
  Y,L,h,p=buildcase(n,.65,1.45,0)
  u=np.arange(len(Y))%312
  w=ramp((u-195)/21)*ramp((254-u)/15)
  X=o['X']+w[:,None]*(Y-o['X'])
  P=contact(X)[0]
  vv=abs(np.rad2deg(np.diff(X[:,6:],axis=0))/h[:,None])
  m=L[:,None]!=np.arange(4)
  print(n,abs(P[:,:,2][m]).max(),P[:,:,2][~m].min(),vv.max(),file=f,flush=True)
  np.savez_compressed('P1359_'+str(n)+'.npz',X=X,P=P,L=L,dt=h)
