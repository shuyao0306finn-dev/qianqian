from pathlib import Path
import numpy as np,json
d=json.loads(Path('P899geo.json').read_text());out=[]
for k in ('P300_Joined','P278_ServiceTray','C71_DFR_motor_RearKeeper','P275_P03','C71_Fuse_RearKeeper'):
 v=np.array(d[k]['vertices'])
 if k!='C71_Fuse_RearKeeper':v=v[(abs(v[:,0])<17)&(v[:,1]>15)&(v[:,1]<27)&(v[:,2]>27)]
 out.append(k+' '+str(len(v)))
 for j in [0,1,2]:
  u,c=np.unique(v[:,j].round(2),return_counts=True);out.append(str(sorted(u[np.argsort(-c)[:14]].tolist())))
 for z in sorted(np.unique(v[:,2].round(2)))[:12]:
  a=v[v[:,2].round(2)==z];out.append(str(z)+' '+str(a[:,:2].min(0).round(2))+' '+str(a[:,:2].max(0).round(2)))
Path('P900.txt').write_text('\n'.join(out))
