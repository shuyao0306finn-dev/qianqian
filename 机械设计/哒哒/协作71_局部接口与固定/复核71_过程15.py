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
    mod.use_self=True
    mod.use_hole_tolerant=True
    mod.object=b
    bm=world_bmesh(probe)
    volume=bm.calc_volume(signed=False)
    bm.free()
    bpy.data.objects.remove(probe,do_unlink=True)
    return volume

from itertools import combinations, product
folder=root/'机械设计/哒哒/协作71_局部接口与固定'
scene=bpy.context.scene;scene.frame_set(1)
sha=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()
def visible(o):return o.type=='MESH' and not o.hide_get() and not o.hide_render and o.name!='StudioFloor'
allv=[o for o in objects if visible(o) and not o.name.startswith(('Visual','HW_01b'))]
hardware=[o for o in allv if o.name.startswith('E') or o.name.startswith('HW_11_MG90S') or o.name.startswith('HW_KneeServo') or o.name=='A67_P_DistalServo']
fasteners=[o for o in allv if o.name.startswith('F71_')]
printed=[o for o in allv if o not in hardware+fasteners]
def stats(o):
 bm=world_bmesh(o)
 todo=set(bm.verts);components=[]
 while todo:
  stack=[todo.pop()];count=0
  while stack:
   v=stack.pop();count+=1
   for e in v.link_edges:
    n=e.other_vert(v)
    if n in todo:todo.remove(n);stack.append(n)
  components.append(count)
 r={'vertices':len(bm.verts),'faces':len(bm.faces),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'loose_vertices':sum(not v.link_faces for v in bm.verts),'zero_area_faces':sum(f.calc_area()<1e-9 for f in bm.faces),'connected_vertex_components':components,'volume_mm3':abs(bm.calc_volume()),'bounds_mm':bounds(o)}
 bm.free();return r
bboxes={o.name:bounds(o) for o in allv}
def overlap(a,b):
 aa,ab=bboxes.get(a.name,bounds(a));ba,bb=bboxes.get(b.name,bounds(b))
 return all(min(ab[i],bb[i])-max(aa[i],ba[i])>1e-5 for i in range(3))
pairs=list(combinations(printed,2))+[(a,b) for a in hardware for b in printed]+[(a,b)for a in fasteners if 'Head' in a.name for b in printed]
clashes=[];exact=0
for a,b in pairs:
 if not overlap(a,b):continue
 exact+=1;v=intersection(a,b)
 if v>.001:clashes.append({'a':a.name,'b':b.name,'volume_mm3':round(v,6)})
print('STATIC',len(pairs),exact,len(clashes),flush=True)
topology={o.name:stats(o) for o in printed}
# 9 speaker rays through THIS belly, not a borrowed geometry result.
bm=world_bmesh(objects['01_LowerBelly_Black']);tree=BVHTree.FromBMesh(bm);rays=[]
for x,y in product([-8,0,8],[-40,-34,-28]):
 h=tree.ray_cast(Vector((x,y,30.899)),Vector((0,0,-1)),40)
 rays.append({'xy':[x,y],'blocked':h[0] is not None})
bm.free()
def box(name,lo,hi):
 me=bpy.data.meshes.new(name);me.from_pydata(list(product(*zip(lo,hi))),[],[(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)]);me.update()
 o=bpy.data.objects.new(name,me);scene.collection.objects.link(o);return o
def corr(label,lo,hi,removed):
 p=box('Analysis_'+label,lo,hi);bpy.context.view_layer.update();hits=[]
 for o in allv:
  if o.name in removed or o.name.startswith('F71_') or o.name.startswith('E71_'):continue
  a,b=bounds(o)
  if any(min(hi[i],b[i])-max(lo[i],a[i])<=1e-5 for i in range(3)):continue
  v=intersection(p,o)
  if v>.001:hits.append({'name':o.name,'volume_mm3':round(v,5)})
 bpy.data.objects.remove(p,do_unlink=True)
 return {'label':label,'lo':lo,'hi':hi,'explicitly_removed':removed,'hits':hits}
upper=['S71_UpperShell_LocalSeat_CandidateB']
traygroup=['03_Upper_Deck_Tray_Printable','E03_S2_PCB','E04_S2_headers_components','E05_S3_PCB','E06_S3_connector_and_module','E15_distribution_piece','C71_S2_RemovableRail','C71_S3_RemovableRail']
moving=['Carrier71_T_Clean','C71_T_RemovableLid','E12_AM1015_mated_battery_half','E13_AM1015_mated_robot_half']
lo,hi=bounds(objects['Carrier71_T_Clean']);lidlo,lidhi=bounds(objects['C71_T_RemovableLid'])
lo=[min(a,b)for a,b in zip(lo,lidlo)];hi=[max(a,b)for a,b in zip(hi,lidhi)]
service=[]
service.append(corr('T_complete_carrier_lift30_BATTERY_BAR_STILL_INSTALLED',lo,[hi[0],hi[1],hi[2]+30],upper+traygroup+moving))
service.append(corr('T_complete_carrier_lift30_after_battery_bar_removed',lo,[hi[0],hi[1],hi[2]+30],upper+traygroup+moving+['C71_Battery_RemovableCrossbar']))
service.append(corr('battery_after_bar_and_tray_removed_up72',[-33.5,-19.5,28.5],[33.5,17.5,122.5],upper+traygroup+['E02_battery_2S','C71_Battery_RemovableCrossbar']))
service.append(corr('T_battery_half_after_lift30_pull_minusY12',[-47,-30,69.5],[-39,-4,76.5],upper+traygroup+moving+['C71_Battery_RemovableCrossbar']))
# Test lid release and unplug relative to the SAME carrier; discrete samples, no continuous claim.
carrier=objects['Carrier71_T_Clean'];lid=objects['C71_T_RemovableLid'];base=lid.matrix_world.copy();lid_samples=[]
for y in [i*.25 for i in range(21)]:
 lid.matrix_world=Matrix.Translation(Vector((0,y,0)))@base;bpy.context.view_layer.update();lid_samples.append({'slide_y':y,'carrier_intersection_mm3':intersection(lid,carrier)})
lid.matrix_world=base;pull_samples=[]
plug=objects['E12_AM1015_mated_battery_half'];basep=plug.matrix_world.copy()
for y in range(13):
 plug.matrix_world=Matrix.Translation(Vector((0,-y,0)))@basep;bpy.context.view_layer.update();pull_samples.append({'pull_y':y,'carrier_intersection_mm3':intersection(plug,carrier)})
plug.matrix_world=basep
# Nominal axial engagement and inventory count, not real threads or load proof.
m2heads=[o.name for o in allv if ('M2x4' in o.name and ('Head' in o.name or 'Heads' in o.name))]

# Actual carrier, cap and both halves translated together; sampled, independent of broad AABB failures.
saved={n:objects[n].matrix_world.copy() for n in moving}
retained=[o for o in allv if o.name not in upper+traygroup+moving+['C71_Battery_RemovableCrossbar'] and not o.name.startswith(('F71_','E71_'))]
lift_samples=[]
for z in [i*.5 for i in range(61)]:
 for n,mat in saved.items():objects[n].matrix_world=Matrix.Translation(Vector((0,0,z)))@mat
 bpy.context.view_layer.update();hits=[]
 for n in moving:
  o=objects[n];lo1,hi1=bounds(o)
  for t in retained:
   lo2,hi2=bounds(t)
   if any(min(hi1[i],hi2[i])-max(lo1[i],lo2[i])<=1e-5 for i in range(3)):continue
   v=intersection(o,t)
   if v>.001:hits.append({'moving':n,'fixed':t.name,'volume_mm3':v})
 lift_samples.append({'lift_z':z,'hits':hits})
for n,mat in saved.items():objects[n].matrix_world=mat
bpy.context.view_layer.update()
print('LIFT_SAMPLE_COLLISIONS',sum(bool(r['hits'])for r in lift_samples),flush=True)
result={'boolean_configuration':{'solver':'EXACT','use_self':True,'use_hole_tolerant':True},'T_carrier_lift_discrete_0p5mm':lift_samples,'model_sha256':sha,'scope':'Expanded static screen of current visible printed parts, electronics/servo proxies and nominal screw heads; all clashes retained for classification, not an assembly pass. Thread shanks intentionally not treated as smooth interference-free fits. Hardware precision varies; 3mm pin budget and source sizes are conditional.','printed_topology':topology,'counts':{'printed':len(printed),'hardware':len(hardware),'pair_tests':len(pairs),'exact_boolean_tests':exact},'static_clashes':clashes,'speaker_rays':rays,'speaker_web_nominal_mm':{'x_pitch8_minus_d2p4':5.6,'y_pitch6_minus_d2p4':3.6},'service_corridors':service,'T_lid_release_discrete':lid_samples,'T_unplug_discrete':pull_samples,'T_wire_budget':{'lead_nominal_mm':150,'end_allowance_assumed_mm':30,'available_assumed_mm':120,'displacement_upper_mm':math.hypot(30,12),'initial_routed_length_upper_mm':120-math.hypot(30,12),'outer_diameter_and_bend_radius':'Unknown; 4.5mm OD / 15mm bend radius are planning assumptions, no actual route pass.'},'M2x4_candidate_total':15,'M2_stock_quantity':'Unconfirmed; no additional purchase authorized or made','m2_head_objects':m2heads}
(folder/'过程15_装配与服务检查.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('TOPOLOGY_BAD',{n:r for n,r in topology.items()if r['nonmanifold_edges']or r['zero_area_faces']},flush=True)
print('CLASHES',clashes,flush=True);print('SERVICE',service,flush=True);print('LID_MAX',max(r['carrier_intersection_mm3']for r in lid_samples),'PULL_MAX',max(r['carrier_intersection_mm3']for r in pull_samples),flush=True)
