from pathlib import Path
import bpy,bmesh,json,hashlib
from mathutils import Vector
folder=Path(__file__).resolve().parent
names=['A67_P_DistalClaw','05c_FrontClaw_Mirrored_Planted','S71_UpperShell_InternalSeat_CandidateA','01_LowerBelly_Black','03_Upper_Deck_Tray_Printable']
records=[]
for name in names:
 o=bpy.data.objects[name];bm=bmesh.new();bm.from_object(o,bpy.context.evaluated_depsgraph_get());bm.transform(o.matrix_world)
 records.append({'name':name,'volume_mm3':abs(bm.calc_volume()),'surface_area_mm2':sum(f.calc_area() for f in bm.faces),'bbox_mm':list(o.dimensions),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges)})
 bm.free()
out={'model_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'records':records,'scope':'Read-only geometry. area*t*1.24mg/mm3 is a thin-wall planning approximation for claws, not manufactured mass or shell/core CAD validation.'}
(folder/'现有几何减重输入.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(out,ensure_ascii=False),flush=True)
