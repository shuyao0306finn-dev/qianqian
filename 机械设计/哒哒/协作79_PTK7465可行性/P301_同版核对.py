from pathlib import Path
import json
d=Path(__file__).parent
g=json.loads(next(d.glob('P291*.json')).read_text(encoding='utf8'))
g['parts']=[p for p in g['parts'] if p['name']!='P156_ConditionalSpacer_0_r13']
for a,b in zip(['P288_2','P156_ConditionalSpacer_0_r10'],[{"name": "P300_Joined", "volume_mm3": 58039.15077790956, "center_mm": [-1.0168688868727638, 1.286357301547658, 32.33084317620261], "bbox_mm": [[-82.80000305175781, 82.80000305175781], [-55.350799560546875, 61.5], [25.0, 53.5]]}, {"name": "P297_DoubleSpacer", "volume_mm3": 18.752557744330527, "center_mm": [86.77515123031546, -61.44542543210647, 26.90683729845971], "bbox_mm": [[83.94354248046875, 89.60675811767578], [-64.36030578613281, -58.53054428100586], [25.015470504760742, 28.79820442199707]]}]):
 next(p for p in g['parts'] if p['name']==a).update(b)
g['scope']='P300 geometry with P264 nominal feet. Wire mass already in budget'
(d/'P301_同版质量轴线足面输入.json').write_text(json.dumps(g),encoding='utf8')
for k in [292,293,294,295]:
 f=next(d.glob(f'P{k}_*.py'));t=f.read_text(encoding='utf-8-sig').replace('P288_2','P300_Joined').replace('P289 current','P300 current').replace('P288 integrated','P300 integrated')
 for j in range(291,296):t=t.replace(f'P{j}_',f'P{j+10}_')
 fn=d/f.name.replace(f'P{k}_',f'P{k+10}_')
 fn.write_text(t,encoding='utf8')
 if k!=293:exec(compile(t,str(fn),'exec'),{'__file__':str(fn)})

