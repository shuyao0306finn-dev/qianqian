import bpy, bmesh, json, math, hashlib
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
root=Path.cwd()
folder=root/'机械设计/哒哒/协作67_前腿机构收口'
objects=bpy.context.scene.objects
def coords(obj):
    return [obj.matrix_world@v.co for v in obj.data.vertices]
def pretty(values):
    return [round(float(v),6) for v in values]
def average(values):
    return sum(values,Vector())/len(values)
def world_bmesh(obj):
    ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh=ev.to_mesh()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bm.transform(ev.matrix_world)
    ev.to_mesh_clear()
    return bm
def bounds(obj):
    pts=coords(obj)
    return [[min(v[i] for v in pts) for i in range(3)],[max(v[i] for v in pts) for i in range(3)]]
def intersection(a,b):
    probe=a.copy()
    bpy.context.scene.collection.objects.link(probe)
    mod=probe.modifiers.new('Transient measurement','BOOLEAN')
    mod.operation='INTERSECT'
    mod.solver='EXACT'
    mod.object=b
    bm=world_bmesh(probe)
    volume=bm.calc_volume(signed=False)
    bm.free()
    bpy.data.objects.remove(probe,do_unlink=True)
    return volume

from itertools import product
folder=root/'机械设计/哒哒/协作70_全件安装续接';scene=bpy.context.scene;scene.frame_set(1)
sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
def box_probe(name,lo,hi):
 verts=list(product(*zip(lo,hi)))
 # product indexes: 000 001 010 011 100 101 110 111
 faces=[(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)]
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
 o=bpy.data.objects.new(name,mesh);scene.collection.objects.link(o);return o
physical=[o for o in objects if o.type=='MESH' and not o.hide_render and not o.hide_get() and o.name!='StudioFloor' and not o.name.startswith(('Visual','HW_01b'))]
checks=[]
for label,lo,hi,removed in [
 ('battery_up_72mm',[-33.5,-21,28],[33.5,16,122],['02_UpperShell_Orange','03_Upper_Deck_Tray_Printable','E02_battery_2S','E03_S2_PCB','E04_S2_headers_components','E05_S3_PCB','E06_S3_connector_and_module','E15_distribution_piece']),
 ('T_battery_half_minusY_12mm_BLOCKED',[-48,-30,39.5],[-40,-4,46.5],['02_UpperShell_Orange','03_Upper_Deck_Tray_Printable','E12_AM1015_mated_battery_half','E03_S2_PCB','E04_S2_headers_components','E05_S3_PCB','E06_S3_connector_and_module','E15_distribution_piece']),
 ('T_pair_lift_20mm',[-48,-18,39.5],[-40,10,66.5],['02_UpperShell_Orange','03_Upper_Deck_Tray_Printable','E12_AM1015_mated_battery_half','E13_AM1015_mated_robot_half','E03_S2_PCB','E04_S2_headers_components','E05_S3_PCB','E06_S3_connector_and_module','E15_distribution_piece']),
 ('T_after_lift20_pull_minusY12',[-48,-30,59.5],[-40,-4,66.5],['02_UpperShell_Orange','03_Upper_Deck_Tray_Printable','E12_AM1015_mated_battery_half','E03_S2_PCB','E04_S2_headers_components','E05_S3_PCB','E06_S3_connector_and_module','E15_distribution_piece'])]:
 if label=='T_after_lift20_pull_minusY12':objects['E13_AM1015_mated_robot_half'].location.z+=20
 p=box_probe('AnalysisOnly_'+label,lo,hi);bpy.context.view_layer.update()
 rows=[]
 for ob in physical:
  if ob.name in removed:continue
  a,b=bounds(ob)
  if any(min(hi[i],b[i])<=max(lo[i],a[i])for i in range(3)):continue
  v=intersection(p,ob)
  if v>.0001:rows.append([ob.name,v])
 checks.append({'path':label,'swept_box_mm':[lo,hi],'removed_or_moving':removed,'intersections_mm3':rows,'scope':'Conservative proxy geometric corridor after explicitly listed removals. Wiring, mounts, tolerance and hand grasp not validated.'})
 bpy.data.objects.remove(p,do_unlink=True)
 if label=='T_after_lift20_pull_minusY12':objects['E13_AM1015_mated_robot_half'].location.z-=20
 bpy.context.view_layer.update()
bm=world_bmesh(objects['01_LowerBelly_Black']);tree=BVHTree.FromBMesh(bm)
rays=[]
for x in [-10,0,10]:
 for y in [-40,-34,-28]:
  p=Vector((x,y,30.899));hit=tree.ray_cast(p,Vector((0,0,-1)),40)
  rays.append({'origin':list(p),'belly_hit':list(hit[0])if hit[0]is not None else None,'distance':hit[3]})
bm.free()
# Separate body visibility checks use only retained top and belly, ignore visual eyes/pane.
trees=[]
for n in ['01_LowerBelly_Black','02_UpperShell_Orange']:
 bm=world_bmesh(objects[n]);trees.append((n,BVHTree.FromBMesh(bm)));bm.free()
optical=[]
for x in [-28.51,0,28.51]:
 for z in [52.65,60.2,67.75]:
  for ax,az in product([-30,0,30],repeat=2):
   direction=Vector((math.tan(math.radians(ax)),-1,math.tan(math.radians(az)))).normalized()
   hit_names=[n for n,t in trees if t.ray_cast(Vector((x,-50.201,z)),direction,100)[0]is not None]
   if hit_names:optical.append([x,z,ax,az,hit_names])
res={'sha256':sha,'service_corridors':checks,'speaker_downward_rays':rays,'optical_reference':{'scope':'81 reference glass-plane rays, not calibrated active pixels; excludes cosmetic pane and future mask/posts/connectors','source_plane_Y_mm':-50.201,'hits':optical,'tested':81}}
(folder/'过程08_维护与声光通路.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf8')
print('SERVICE',checks);print('SPEAKER blocked',sum(r['belly_hit']is not None for r in rays),'/9');print('OLEDref ray hits',len(optical),'/81')

