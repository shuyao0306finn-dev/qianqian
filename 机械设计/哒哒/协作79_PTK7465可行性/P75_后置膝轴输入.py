from pathlib import Path
import json,itertools,numpy as np
folder=Path(__file__).resolve().parent
exec(compile((folder/'P60_新轴质量与移重必要条件.py').read_text(encoding='utf8').split('for omit in [2,3]:')[0],'ownP60_functions','exec'))
new=json.loads((folder/'P74_后足承力与采样检查输入.json').read_text(encoding='utf8'));geom={r['name']:r for r in new['records']}
kp[2:,1]=42.3
for i in [2,3]:
 foot[i]=np.array(geom[f'P20_Foot_{i}']['vertices_mm']);full[i]=foot[i][ConvexHull(foot[i]).vertices]
 for r in rows:
  if r['motion_group']==f'hip_{i}'and r['mass']==[13,13]:
   o=geom[f'P20_PTK_{i}_BODY'];r.update(center=np.mean(o['bbox'],axis=1).tolist(),corners=corners(o['bbox']).tolist())
  if r['motion_group']==f'knee_{i}'and r['name'].endswith('_horn_mounting_hardware'):r.update(center=kp[i].tolist(),corners=[kp[i].tolist()])
  if r['name']in ['06a_RearLeg_Right_Teardrop_Orange','06b_RearLeg_Left_Teardrop_Orange']and r['motion_group']==f'knee_{i}':
   o=geom[f'P20_Foot_{i}'];r.update(mass=[o['volume_mm3']*.00124*.9,o['volume_mm3']*.00124*1.1],center=o['volume_centroid_mm'],corners=corners(o['bbox']).tolist())
 for label,group,names in [('secondary_upper',f'hip_{i}',[f'P70_UpperBearing_{i}',f'P71_BearingStay_{i}_0',f'P71_BearingStay_{i}_1']),('journal_core',f'knee_{i}',[f'P69_LowerJournal_{i}',f'P70_FootCore_{i}'])]:
  selected=[geom[n]for n in names];box=[[min(o['bbox'][j][0]for o in selected),max(o['bbox'][j][1]for o in selected)]for j in range(3)];rows.append({'name':f'P75_new_{label}_{i}','motion_group':group,'mass':[0,sum(o['volume_mm3']for o in selected)*.00136],'center':np.mean(box,axis=1).tolist(),'corners':corners(box).tolist()})
# Retain prior unrealized lower/front budgets in addition to new geometry as a sensitivity cap;
# this is deliberately not a realized BOM or a measured mass interval.
lo=np.array([r['mass'][0]for r in rows]);hi=np.array([r['mass'][1]for r in rows]);nom=(lo+hi)/2;cc=[np.array(r['corners'])for r in rows];nc=np.array([r['center']for r in rows]);groups=[r['motion_group']for r in rows]
