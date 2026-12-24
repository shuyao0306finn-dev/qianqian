from pathlib import Path
import numpy as np,json
exec(Path('P1246.py').read_text(encoding='utf-8-sig').split('rep={}')[0])
x=np.loadtxt('P1246.csv',delimiter=',',skiprows=1)
for k in range(934,-1,-1):
 delay=T[k+1]-T[k]
 if x[k+1,5]+delay<x[k,5]-1e-6:
  x[k]=x[k+1];x[k,0]=k;x[k,3]+=delay;x[k,5]+=delay
assert (x[:,1]>=x[:,0]).all()
assert np.diff(T[:936]+x[:,5]).min()>-1.1e-6
np.savetxt('P1247.csv',x,delimiter=',',header='request,brake,hold,wait_s,ramp_s,total_s,tail5_mm,tail6_mm,max_z_mm',comments='',fmt=['%d']*3+['%.7f']*6)
Path('P1247.json').write_text(json.dumps(dict(tails=len(set(map(tuple,x[:,1:3]))),maxwait=x[:,3].max(),mean=x[:,5].mean(),worst=x[x[:,5].argmax()].tolist(),minTail=x[:,6:8].min(0).tolist(),maxz=x[:,-1].max(),example=x[380].tolist(),brake=x[:,4].min())))
