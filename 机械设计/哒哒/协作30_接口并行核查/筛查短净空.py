from pathlib import Path
import cadquery as cq,json
p=Path('机械设计/哒哒/协作30_接口并行核查')
a=cq.Assembly.importStep(str(p.parent/'V3_屏窗装配复核/整机审核装配.step'))
selected={k.name:k.shapes[0].located(k.loc) for k in a.children if k.name.startswith(('14_','15_','16_','02_','03_'))}
t=cq.Assembly.importStep(str(p/'S2托盘开窗与H7包络_仅布局草案.step'))
selected.update({k.name:k.shapes[0].located(k.loc) for k in t.children if k.name.startswith('open_tray')})
b=cq.Workplane('XY').box(34.4,26.4,6.5,centered=(False,False,False)).translate((13.8,-28.2,58.5)).val()
checks={k:round(abs(s.intersect(b).Volume()),5) for k,s in selected.items()}
report=p/'载板与H7筛查.json'; data=json.loads(report.read_text(encoding='utf-8'));data['alternative_lower_reserve']={'Z_mm':[58.5,65],'footprint_mm':[[13.8,-28.2],[48.2,-1.8]],'overlaps_mm3':checks};report.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');print(checks)
