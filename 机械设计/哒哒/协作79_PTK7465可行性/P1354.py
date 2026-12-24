import numpy as np
with open('P1354.txt','w')as f:
 for i in range(10):
  a=np.load(f'P1345_{i}.npz');L=a['L'][:312];print(i,[(j,int(L[j]))for j in np.where(L!=np.roll(L,1))[0]],file=f)
