from pathlib import Path
import json,numpy as np
folder=Path(__file__).resolve().parent
exec(compile((folder/'P64_前钳准备落脚筛查.py').read_text(encoding='utf8').split('initial=')[0],'ownP64_functions','exec'))
original=[p.copy()for p in cc];oldlo=lo.copy();oldhi=hi.copy();cases=[]
for scale in [0,.25,.5,1]:
 cc=[nc[i]+scale*(p-nc[i])for i,p in enumerate(original)]
 cases.append({'label':'all_CG_box_scale','scale':scale,'mass_interval_retained':True,'margins_mm':[area_margin(np.zeros(14),i)for i in range(4)]})
cc=[p.copy()for p in original]
for radius in [0,2,5,10]:
 cc=[p.copy()for p in original]
 for i,r in enumerate(rows):
  if r['name']=='E02_battery_2S':cc[i]=nc[i]+np.array([[x,y,z]for x in [-radius,radius]for y in [-radius,radius]for z in [0]])
 cases.append({'label':'battery_CG_xy_radius_mm','radius':radius,'margins_mm':[area_margin(np.zeros(14),i)for i in range(4)]})
cc=[nc[i][None,:]for i in range(len(rows))];lo=nom.copy();hi=nom.copy();cases.append({'label':'all_nominal_only_NOT_evidence','margins_mm':[area_margin(np.zeros(14),i)for i in range(4)]})
out={'scope':'Sensitivity of P60/64 conditional input, not new physical data or validated CG bounds. Shrinking boxes does not establish that hardware meets them. This identifies evidence requirements rather than changing facts to force a pass.','cases':cases}
(folder/'P65_质量质心敏感性结果.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(out,ensure_ascii=False))
