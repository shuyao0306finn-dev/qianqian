from pathlib import Path
import numpy as np
with open('P1362.txt','w') as f:
 for n in [1,4]:
  y=np.load('P1359_%d.npz'%n)
  for k in range(228,237):
   print(n,k,y['L'][k],round(y['P'][k,0,2],3),[round(float(np.load('P%d.npy'%i,mmap_mode='r')[:,:,n,:,(k-1)::312].min()),3) for i in [1346,1357,1360]],file=f)
