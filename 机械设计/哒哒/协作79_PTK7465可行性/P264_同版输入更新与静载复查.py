from pathlib import Path
import json,subprocess,sys
d=Path(__file__).parent
g=json.loads(next(d.glob("P238_*.json")).read_text(encoding="utf8"))
for i,b in enumerate([{"name": "P262_Arc_0", "volume_mm3": 5550.9202781489375, "center_mm": [83.90977514486907, -37.4566627422569, 38.163632332686895], "bbox_mm": [[51.40632629394531, 108.25653076171875], [-66.49003601074219, -8.449896812438965], [14.346376419067383, 71.2956771850586]]}, {"name": "P262_Arc_1", "volume_mm3": 5676.981202241386, "center_mm": [-79.11920027294447, -39.37313032211002, 37.012435993966534], "bbox_mm": [[-108.26042938232422, -50.403690338134766], [-66.48957824707031, -3.3500051498413086], [14.342643737792969, 71.29571533203125]]}]):
 p=next(p for p in g['parts'] if p['name']==['P160_FrontUpper_0','P172_FrontUpper_1'][i])
 p.update(b)
g['scope']='P262 updated two front supports from live Blender, other P238 inputs unchanged'
(d/'P264_同版质量轴线足面输入.json').write_text(json.dumps(g),encoding='utf8')
for k in [240,242,244]:
 f=next(d.glob(f'P{k}_*.py'))
 t=f.read_text(encoding='utf-8-sig').replace("P237/P238","P262").replace('P238_', 'P264_').replace('P240_', 'P265_').replace('P242_真实轴','P266_设计轴').replace('P244_', 'P267_')
 name=f.name.replace(f'P{k}_', 'P'+str({240:265,242:266,244:267}[k])+'_').replace('真实轴','设计轴')
 if k==242:t=t.split('result=')[0]
 (d/name).write_text(t,encoding='utf8')
 if k!=242:subprocess.run([sys.executable,str(d/name)],check=True,stdout=subprocess.DEVNULL)
for k in [265,267]:
 r=json.loads(next(d.glob(f'P{k}_*.json')).read_text(encoding='utf8'))
 if k==265:print(r['nominal_mass_g'],r['mass_range_g'],r['current_nominal_cg_mm'],r['support_and_statics'][0],r['support_and_statics'][1])
 else:print(r['chosen'],[p['minimum_nominal_margin_mm'] for p in r['rear_reposition_paths']])
