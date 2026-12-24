from pathlib import Path
import numpy as np,json
d=np.load('P1061geo.npz')
a=json.loads(Path('P1061.json').read_text(encoding='utf8'))['axes']
with open('P1062.txt','w')as f:
 for k in d.files:
  if k.startswith('HW_')and k.endswith('_p'):
   print(k,file=f)
   for z in np.unique(d[k][:,2].round(3)):
    v=d[k][np.round(d[k][:,2],3)==z]
    print(z,len(v),v.min(0)[:2].round(3),v.max(0)[:2].round(3),file=f)
 for i,r in enumerate(a):
  o=r['knee_mm'];v=np.array(r['knee_axis'])
  for prefix in ['P20_PTK_'+str(i)+'_SHAFT','P20_PTK_'+str(i)+'_BODY',('P156_HornPlanEnvelope_' if i<2 else 'P191_RearHornPlanEnvelope_')+str(i)]:
   p=d[prefix+'_p']-o
   print(prefix, (p@v).min(),(p@v).max(),np.linalg.norm(np.cross(p,v),axis=1).min(),np.linalg.norm(np.cross(p,v),axis=1).max(),file=f)
