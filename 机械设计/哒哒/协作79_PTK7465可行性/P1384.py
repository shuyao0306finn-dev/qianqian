from P1383 import *
with open('P1384.txt','w')as f:
 for n in range(10):
  y=np.load('P1380_%d.npz'%n)
  X,L,h,P=patch(y,[-.6,0,0] if n in [1,3,6,8] else [0,0,0]) if n in [1,3,6,8] else [y[k] for k in ['X','L','dt','P']]
  v=np.rad2deg(np.diff(X[:,6:],axis=0))/h[:,None]
  print(n,h.sum(),abs(v).max(),abs(2*np.diff(v,axis=0)/(h[1:]+h[:-1])[:,None]).max(),abs(P[:,:,2][L[:,None]!=np.arange(4)]).max(),file=f)
  np.savez_compressed('P1384_'+str(n)+'.npz',X=X,L=L,dt=h,P=P)
