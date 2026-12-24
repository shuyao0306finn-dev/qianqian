import numpy as np
from pathlib import Path
g=np.load('P1346.npy').min((0,1,3))
with open('P1353.txt','w')as f:
 for n in [1,4,0]:
  y=np.load('P1345_%d.npz'%n);L=y['L'];P=y['P'];d=y['dt'];t=np.r_[0,np.cumsum(d)]
  for k in range(219,244) if n!=0 else range(134,146):
   print(n,k,int(L[k]),round(t[k],4),round(P[k,L[k],2],3),np.round(P[k,L[k],:2]-P[k-1,L[k],:2],2),round(g[n,k-1],2),file=f)
