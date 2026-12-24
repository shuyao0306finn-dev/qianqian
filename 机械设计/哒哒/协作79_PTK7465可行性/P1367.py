from pathlib import Path
import numpy as np
with open('P1367.txt','w')as f:
 for n in range(10):
  d=np.load('P1363_%d.npz'%n)
  X,L,h,P=[d[k] for k in ['X','L','dt','P']]
  for i in np.flatnonzero((L==0)&(np.roll(L,1)<0)):
   h[i-3:i+3]*=[1.08,1.32,1.66,1.35,1.17,1.05]
  v=np.rad2deg(np.diff(X[:,6:],axis=0))/h[:,None]
  print(n,h.sum(),abs(v).max(),abs(2*np.diff(v,axis=0)/(h[1:]+h[:-1])[:,None]).max(),file=f)
  np.savez_compressed('P1367_'+str(n)+'.npz',X=X,L=L,dt=h,P=P)
