import json
from pathlib import Path
import cadquery as cq
p=Path('机械设计/哒哒/M03_宽体重建');a=json.loads((p/'检查记录.json').read_text(encoding='utf-8'));parts={k:v for k,v in a.items() if k!='summary'}
s=cq.importers.importStep(str(p/'M03_宽体结构装配.step')).val();b=s.BoundingBox()
x={'part_count':len(parts),'invalid_parts':sum(not v['valid'] for v in parts.values()),'part_solids_sum':sum(v['solids'] for v in parts.values()),'assembly_valid':s.isValid(),'assembly_solids':len(s.Solids()),'assembly_bounds_mm':[b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax],'model_reference_height_difference_mm':a['summary']['model_top']-a['summary']['reference_top'],'pair_hits':len(a['summary']['pair_hits']),'units':'mm STEP exporter default; STL import must select mm'}
(p/'装配重读报告.json').write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8');print(x)
