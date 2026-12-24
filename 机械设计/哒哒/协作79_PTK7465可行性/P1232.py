import numpy as np
d=np.load('P1231.npz');s=d['S'].min(0);L=d['L'];dt=d['dt'];t=np.r_[0,np.cumsum(dt)]
with open('P1232.txt','w')as f:
 for a in np.split(np.arange(312),np.flatnonzero(np.diff(L[:312]))+1):
  b=np.r_[a,a+312,a+624]
  print(a[0],a[-1],L[a[0]],round(t[a[-1]+1]-t[a[0]],3),s[:,b].min(1).round(3),file=f)
 for i in range(0,312,12):
  b=np.arange(i,i+12)[:,None]+np.arange(3)*312
  print(i,t[i].round(3),s[:,b].min((1,2)).round(2),file=f)
