from pathlib import Path
exec(Path('P1311.py').read_text(encoding='utf-8-sig').split('for args in list(motions') [0].replace('P1311.json','P1330.json'))
z=np.tile(np.load('P1329.npy'),3)
p=np.loadtxt('P1318.csv',delimiter=',',skiprows=1)
r=[]
full[:]=[v[:1] for v in full]
for n,X,L,dt,P in test():
 d=dt*z
 assert abs(dt.sum()-d.sum())<1e-7
 def vals(h):
  v=np.diff(X[:,6:],axis=0)/h[:,None];a=2*np.diff(v,axis=0)/(h[1:]+h[:-1])[:,None]
  return [np.degrees(abs(v).max()),np.degrees(abs(a).max())]
 r.append(vals(dt)+vals(d))
 evaluate(n,X,L,d,P)
T=np.r_[0,np.cumsum(np.tile(d[:312],4))]
for row in p:
 k,j,i=row[:3].astype(int)
 assert np.all(np.tile(z[:312],4)[max(0,j-1):i+1]==1)
 row[3]=T[j]-T[k];row[5]=row[3]+row[4]
assert np.diff(T[:936]+p[:,5]).min()>-2e-6
np.savetxt('P1330stop.csv',p,delimiter=',',header='request,brake,hold,wait_s,ramp_s,total_s,ubec_mm,max_z_mm',comments='')
np.savetxt('P1330dt.csv',np.c_[np.arange(936),dt,d],delimiter=',',header='index,old_s,new_s',comments='')
Path('P1330.txt').write_text(str([d.sum(),np.max(r,0),p[:,5].mean(),p[:,5].max()]))

