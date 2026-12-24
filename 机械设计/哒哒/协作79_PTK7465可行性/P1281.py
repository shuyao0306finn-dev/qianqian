from P1280 import *
from pathlib import Path
plan=np.loadtxt('P1247.csv',delimiter=',',skiprows=1)
T=np.r_[0,np.cumsum(np.tile(np.load("P1234.npz")['dt'][:312],4))]
stats={(int(j),int(i)):r for j,i,_,r in np.loadtxt('P1278.csv',delimiter=',',skiprows=1)}
v=np.array([stats[tuple(row[1:3])]for row in plan])
new=plan.copy()
for k in np.where(v<.66)[0]:
 a=plan[(v>=.66)&(plan[:,1]>=k)]
 ti=T[a[:,1].astype(int)]-T[k]+a[:,4]
 j=ti.argmin();new[k]=a[j];new[k,0]=k;new[k,3]=ti[j]-new[k,4];new[k,5]=ti[j]
new[:,7]=[stats[tuple(row[1:3])]for row in new]
assert new[:,7].min()>=.66 and (np.diff(T[:936]+new[:,5])>=-2e-6).all()
np.savetxt('P1281.csv',new[:,[0,1,2,3,4,5,7,8]],delimiter=',',header='request,brake,hold,wait_s,ramp_s,total_s,ubec_mm,max_z_mm',comments='',fmt=['%d']*3+['%.7f']*5)
with open('P1281.txt','w') as f:
 print((v<.66).sum(),new[:,7].min(),new[:,5].mean(),new[:,5].max(),(new[:,5]-plan[:,5]).max(),file=f)
 print(np.unique(new[v<.66,1:3],axis=0),file=f)
 for x in [-1,13]:
  for z in range(71,83):
   print(x,z,''.join(str(min(9,int(4*d[tuple(s+[x,y,z])])))for y in range(-32,-15)),file=f)
