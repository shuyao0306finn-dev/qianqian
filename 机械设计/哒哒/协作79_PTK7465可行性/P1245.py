from pathlib import Path
import numpy as np, json,csv
rows=[]
for Vlim in [5,4.8]:
 for reg in [4.95,5.,5.05]:
  for loss in [0,.03,.05]:
   for shared in [0,.03]:
    for frac in [.25,.4]:
     cap=(reg-Vlim-loss-shared)/(.03+.15*frac)
     rows.append([Vlim,reg,loss,shared,frac,round(max(0,cap),4),round(min(2.34,max(0,cap)),4)])
with open('P1245.csv','w',newline='')as f:
 w=csv.writer(f);w.writerow(['required_servo_V','reg_V','additional_loss_V','hip_common_drop_V','heavy_knee_share','drop_limit_K_A','also_Vin_screen_K_A']);w.writerows(rows)
out={}
for f in sorted(Path.cwd().glob('P1226_P1220_*.npz')):
 x=np.load(f)['X'];dt=np.load('P1234.npz')['dt'];rate=np.abs(np.degrees(np.diff(x[:,6:],axis=0))/dt[:,None])
 out[f.stem]={}
 for t in [1,10,30]:
  mask=(rate[:,4:]>t).all(1);b=np.flatnonzero(np.diff(np.r_[0,mask,0]))
  out[f.stem][t]=[dt[mask].sum(),max([dt[i:j].sum()for i,j in b.reshape(-1,2)]or[0]),dt[(rate>t).all(1)].sum()]
Path('P1245.json').write_text(json.dumps(out))
