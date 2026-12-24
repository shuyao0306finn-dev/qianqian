import bpy,bmesh,json,hashlib
from pathlib import Path
folder=Path(__file__).resolve().parent
path=Path(bpy.data.filepath)
out={'model_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'parts':[],'scope':'Topology/components/volume and preserved geometry only; NOT thickness/self-intersection/strength/fit/motion acceptance.'}
for name in ['B75_ClawSkin_1p2_working','B75_LoadCore_EarCradle_Ribs']:
 o=bpy.data.objects[name];bm=bmesh.new();bm.from_mesh(o.data);bm.transform(o.matrix_world);todo=set(bm.verts);sizes=[]
 while todo:
  stack=[todo.pop()];count=0
  while stack:
   v=stack.pop();count+=1
   for e in v.link_edges:
    w=e.other_vert(v)
    if w in todo:todo.remove(w);stack.append(w)
  sizes.append(count)
 out['parts'].append({'name':name,'volume_mm3':abs(bm.calc_volume()),'solid_PLA_mass_g':abs(bm.calc_volume())*.00124,'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'components':sizes,'minimum_z_mm':min(v.co.z for v in bm.verts)})
 assert len(sizes)==1 and not any(not e.is_manifold for e in bm.edges),name
 bm.free()
names=['01_LowerBelly_Black','S71_UpperShell_InternalSeat_CandidateA','03_Upper_Deck_Tray_Printable','E01_OLED17009']
def identity(name):
 o=bpy.data.objects[name];return hashlib.sha256(repr(([tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],[tuple(r) for r in o.matrix_world])).encode()).hexdigest()
current={n:identity(n) for n in names}
frame=bpy.data.objects['B75_DistalCaseFrame'].matrix_world
from mathutils import Vector
out['OEM_registered_world_points_mm']={label:list(frame@Vector(p)) for label,p in [('ear_left',(-8.8,0,0)),('ear_right',(19.6,0,0)),('shaft_base',(0,8.48,0)),('shaft_tip',(0,11.48,0))]}
baseline=folder.parent/'协作72_真实线束与后腿/Crab72_Harness.blend';out['baseline_sha256']=hashlib.sha256(baseline.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(baseline))
out['protected_geometry_and_world_matrix_equal']={n:current[n]==identity(n) for n in names}
assert all(out['protected_geometry_and_world_matrix_equal'].values())
(folder/'过程32_拓扑与保护件核对.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(out,ensure_ascii=False),flush=True)
