import numpy as np
with open('P1374.txt','w')as f:
 for n in range(10):
  y=np.load(f'P1371_{n}.npz')
  X,L,h,P=[y[k]for k in ['X','L','dt','P']]
  phase=np.arange(len(h))%312
  factor=np.interp(phase,[0,132,136,140,144,180,185,187,193,311],[1,1,1.46,1.46,1,1,1.24,1.24,1,1])
  h*=factor
  v=np.rad2deg(np.diff(X[:,6:],axis=0))/h[:,None]
  print(n,h.sum(),abs(v).max(),abs(2*np.diff(v,axis=0)/(h[1:]+h[:-1])[:,None]).max(),file=f)
  np.savez_compressed('P1374_'+str(n)+'.npz',X=X,L=L,dt=h,P=P)
