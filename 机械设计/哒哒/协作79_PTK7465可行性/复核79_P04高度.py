import bpy,bmesh,json,math,hashlib
from pathlib import Path
from mathutils import Vector,Quaternion
from mathutils.kdtree import KDTree
folder=Path(__file__).resolve().parent
knee=bpy.data.objects['A67_P_KneeAxis_Model'];q=knee.matrix_world.translation.copy();axis=knee.matrix_world.to_3x3()@Vector((0,0,1));axis.normalize();R=Quaternion(axis,math.radians(48.2773304)).to_matrix()
new=bpy.data.objects['PTK79_ClawRootReprofile_SkinCandidate'];bm=bmesh.new();bm.from_mesh(new.data);bm.transform(new.matrix_world);points=[v.co.copy()for v in bm.verts]
todo=set(bm.verts);components=[]
while todo:
 stack=[todo.pop()];count=0
 while stack:
  v=stack.pop();count+=1
  for e in v.link_edges:
   w=e.other_vert(v)
   if w in todo:todo.remove(w);stack.append(w)
 components.append(count)
original=bpy.data.objects['A67_P_DistalClaw'];orig=[original.matrix_world@v.co for v in original.data.vertices];contact=[v for v in orig if abs(v.z)<.002]
roundpt=lambda v:tuple(round(x,4)for x in v)
newcontact={roundpt(v)for v in points if abs(v.z)<.002};missing=[roundpt(v)for v in contact if roundpt(v)not in newcontact]
tree=KDTree(len(points))
for i,p in enumerate(points):tree.insert(p,i)
tree.balance();contact_deviation=max(tree.find(p)[2]for p in contact)
out={'model_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'components':components,'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'volume_mm3':abs(bm.calc_volume()),'solid_PLA_mass_g':abs(bm.calc_volume())*.00124,'stand_minimum_z_mm':min(p.z for p in points),'old_contact_vertex_count':len(contact),'old_contact_vertices_missing_at_round0p0001mm':len(missing),'hold_knee_design_deg':48.2773304,'held_original_contact_minimum_z_mm':min((q+R@(p-q)).z for p in contact),'held_all_claw_minimum_z_mm':min((q+R@(p-q)).z for p in points),'scope':'Right-side candidate only, inherited conditional axis. Geometry height/topology checks, NOT real8axis, minimum thickness, self-intersection, strength, retention, assembly or dynamic validation.'}
out['old_contact_to_actual_new_mesh_max_distance_mm']=contact_deviation
out['held_actual_new_contact_minimum_z_mm']=min((q+R@(p-q)).z for p in points if abs(p.z)<.002)
assert len(components)==1 and out['nonmanifold_edges']==0
assert contact_deviation<.001
assert out['held_all_claw_minimum_z_mm']>=10
assert out['held_original_contact_minimum_z_mm']>=19.999
bm.free();(folder/'P04_修形高度与拓扑.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(out,ensure_ascii=False),flush=True)
