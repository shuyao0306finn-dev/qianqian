import numpy as np,json
from pathlib import Path
from scipy.spatial.distance import cdist
R=np.load('P1308.npy')
def box(x,c,w):return np.linalg.norm(np.maximum(0,abs(x-c)-np.array(w)/2),axis=-1)
def fine(x):return np.concatenate([np.linspace(u,v,4,endpoint=False) for u,v in zip(x,x[1:])]+[x[-1:]])
with open('P1310.txt','w')as f:
 for i in range(8):
  c=np.array([2,-7,81])+[0,-1.5*max(0,i-3),1.5*(i+1)]
  a,b,t=map(fine,R[:,i])
  print(i+1,round(cdist(a,b).min(),3),[round(box(x[32:],c,[43,17,7]).min(),2)for x in [a,b,t]],round(box(a,[-23,-13,78],[11,4.1,10]).min(),3),file=f)
