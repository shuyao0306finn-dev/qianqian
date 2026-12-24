import numpy as np
with open('P1365.txt','w')as f:
 for j in [1345,1359,1363]:
  rates=[]
  for n in range(10):
   d=np.load('P%d_%d.npz'%(j,n));h=d['dt'];v=np.rad2deg(np.diff(d['X'][:,6:],axis=0))/h[:,None]
   rates.append([abs(v).max(),abs(2*np.diff(v,axis=0)/(h[1:]+h[:-1])[:,None]).max(),abs(v[225:235,4]).max()])
  print(j,np.max(rates,0),file=f)
