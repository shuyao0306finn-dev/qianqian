import numpy as np,json
d=np.load("P1234.npz")['dt']
for n in [1236,1247]:
 a=np.loadtxt(f'P{n}.csv',delimiter=',',skiprows=1)
 t=a[:,5];v=np.roll(t,-1);r=np.roll(t[:312],-1)
 print(n,np.average(t,weights=d),np.average(v+d/2,weights=d),max(v+d),int((v+d).argmax()),sum(a[:,2]>936),abs(t[:312]-t[312:624]).max())
