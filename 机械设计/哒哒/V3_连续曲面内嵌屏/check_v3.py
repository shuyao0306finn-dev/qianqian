from pathlib import Path
import json
import cadquery as cq
h=Path(__file__).parent;a={}
for p in h.glob('*.step'):
 if not p.name[:2].isdigit():continue
 s=cq.importers.importStep(str(p)).val();b=s.BoundingBox();a[p.stem]={'valid':s.isValid(),'solids':len(s.Solids()),'bounds':[b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax]}
r={'parts':a,'units':'mm','exact_skin_checks':'Interrupted after extended computation without result; NOT passed','motion':'not checked','reference_top':91.98785093467359,'max_z':max(v['bounds'][5] for v in a.values()),'invalid':sum(not v['valid'] for v in a.values())}
(h/'检查记录.json').write_text(json.dumps(r,indent=2),encoding='utf-8');print(len(a),r['invalid'],r['max_z'])
