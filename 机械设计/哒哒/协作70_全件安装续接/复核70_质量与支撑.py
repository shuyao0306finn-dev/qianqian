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

folder=root/'机械设计/哒哒/协作70_全件安装续接'
scene=bpy.context.scene;scene.frame_set(1)
old=json.loads((root/'机械设计/哒哒/协作67_前腿机构收口/过程04_质量支撑与载荷尺度.json').read_text(encoding='utf8'))
mass=old['mass_sources']
for n in list(mass):
 if n.startswith(('HW_01_','HW_02_','HW_03_','HW_04_','HW_05_','HW_06_','HW_08_','HW_09_','HW_10_')):del mass[n]
def centroid_volume(obj):
 bm=world_bmesh(obj)
 origin=average([v.co for v in bm.verts])
 bmesh.ops.triangulate(bm,faces=list(bm.faces))
 V=0.;moment=Vector()
 for face in bm.faces:
  a,b,c=(v.co-origin for v in face.verts)
  v=a.dot(b.cross(c))/6
  V+=v;moment+=(a+b+c)*(.25*v)
 bm.free()
 return origin+moment/V,abs(V)

o=objects['03_Upper_Deck_Tray_Printable'];c,v=centroid_volume(o)
mass[o.name]={'center_XYZ_mm':pretty(c),'mass_g':[v*.0005,v*.00124],'source':'Current GUI-cut tray mesh; unmeasured effective PLA density range 0.50..1.24 g/cm3'}
src=json.loads((root/'机械设计/哒哒/v5_3_Blender工程复核/零件质量与安装台账.json').read_text(encoding='utf8'))['mass_and_identity']
for o in objects:
 if not o.name.startswith('E') or o.hide_get() or o.hide_render or o.name.startswith(('E17','E18')):continue
 key='E10_fuse_holder' if o.name.startswith('E10')else o.name
 record=src[key]
 lo,hi=bounds(o);c=Vector([(a+b)/2 for a,b in zip(lo,hi)])
 mass[o.name]={'center_XYZ_mm':pretty(c),'mass_g':record['range_g'],'source':record['source']+'; box centroid assumed; mass not weighed. E08 range includes E17/E18 bezel and rocker, no added mass for those duplicate envelopes.'}
 if o.name.startswith('E08'):
  mass[o.name]['center_XYZ_mm']=[0,47,59.1]
def hull(points):
 points=sorted(set(points))
 def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 def chain(pts):
  ls=[]
  for p in pts:
   while len(ls)>=2 and cross(ls[-2],ls[-1],p)<=1e-9:ls.pop()
   ls.append(p)
  return ls
 return chain(points)[:-1]+chain(reversed(points))[:-1]
feet=['A67_P_DistalClaw','05c_FrontClaw_Mirrored_Planted','06a_RearLeg_Right_Teardrop_Orange','06b_RearLeg_Left_Teardrop_Orange']
hulls={};areas={}
for n in feet:
 ob=objects[n];verts=coords(ob)
 ob.data.calc_loop_triangles()
 triangles=[[verts[i] for i in t.vertices] for t in ob.data.loop_triangles if all(abs(verts[i].z)<.002 for i in t.vertices)]
 hulls[n]=hull([tuple(v[:2]) for tri in triangles for v in tri])
 areas[n]=sum(abs((t[1].x-t[0].x)*(t[2].y-t[0].y)-(t[1].y-t[0].y)*(t[2].x-t[0].x))/2 for t in triangles)
# Objects, masses and their pivots move together for the saved first-knee trial.
transform_map={n:objects[n].matrix_world.copy() for n in ('A67_P_DistalClaw','A67_P_DistalServo')}
nominal={n:(r['mass_g'][0]+r['mass_g'][1])/2 for n,r in mass.items()}
def moving_center(n,frame):
 r=mass[n]
 if n in transform_map:
  return objects[n].matrix_world@transform_map[n].inverted()@Vector(r['center_XYZ_mm'])
 if n=='A67_P_DistalHardware_Estimated':
  return objects['A67_P_KneeAxis_Model'].matrix_world.translation
 return Vector(r['center_XYZ_mm'])
def min_ratio(direction,centers):
 values=[]
 intervals=[]
 for n,r in mass.items():
  c=centers[n]
  if 'location_min_mm' in r:
   c=Vector([lo if d>0 else hi for d,lo,hi in zip(direction,r['location_min_mm'],r['location_max_mm'])])
  values.append(sum(d*p for d,p in zip(direction,c)))
  intervals.append(r['mass_g'])
 current=sum(v*nominal[n] for n,v in zip(mass,values))/sum(nominal.values())
 for _ in range(60):
  weights=[hi if v<current else lo for v,(lo,hi) in zip(values,intervals)]
  nxt=sum(w*v for w,v in zip(weights,values))/sum(weights)
  if abs(nxt-current)<1e-10:return nxt
  current=nxt
 return current
def support(omit,centers):
 polygon=hull([p for n,pts in hulls.items() if n!=omit for p in pts])
 cg=sum((centers[n]*nominal[n] for n in mass),Vector())/sum(nominal.values())
 lower=1e6;nom=1e6;normal=None
 for a,b in zip(polygon,polygon[1:]+polygon[:1]):
  length=math.dist(a,b);d=((a[1]-b[1])/length,(b[0]-a[0])/length)
  k=d[0]*a[0]+d[1]*a[1]
  score=min_ratio(d,centers)-k
  if score<lower:lower=score;normal=d
  nom=min(nom,d[0]*cg.x+d[1]*cg.y-k)
 return {'nominal_margin_mm':round(nom,5),'interval_worst_margin_mm':round(lower,5),'limiting_inward_XY':pretty(normal),'projection_shift_to_3mm_mm':round(max(0,3-lower),5)}
frames={}
for frame in (1,20,40,60,80):
 scene.frame_set(frame)
 centers={n:moving_center(n,frame) for n in mass}
 cg=sum((centers[n]*nominal[n] for n in mass),Vector())/sum(nominal.values())
 active=[n for n in feet if min(p.z for p in coords(objects[n]))<.002]
 frames[str(frame)]={'nominal_center_XYZ_mm':pretty(cg),'geometric_active_feet':active,'support_when_lifted_P_claw':support('A67_P_DistalClaw',centers)}
scene.frame_set(1)
centers={n:moving_center(n,1) for n in mass}
release={n:support(n,centers) for n in feet}
total_max=sum(r['mass_g'][1] for r in mass.values())
rear_pressure=total_max*.001*9.80665/min(areas[n] for n in feet[2:])
g_load=total_max*.001*9.80665
lever=max(abs((Vector((p[0],p[1],0))-objects['A67_P_KneeAxis_Model'].matrix_world.translation).cross(Vector((0,0,1))).dot((objects['A67_P_KneeAxis_Model'].matrix_world.to_3x3()@Vector((0,0,1))).normalized())) for p in hulls['A67_P_DistalClaw'])
result={'model_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'scope':'Current v70 electronics positions and modified tray, revised individually split archived component mass intervals, enclosing switch mass includes bezel and rocker. Geometric centers assumed; no installed weighing. Equivalent missing hardware clusters remain assumed. Sole shape projection only, no measured friction, compliance, execution, full eight-axis assembly or reachable body shift. The single-foot whole-weight force is an intentionally conservative scale, not solved actual three-foot reactions.','mass_sources':mass,'total_mass_interval_g':[sum(r['mass_g'][0] for r in mass.values()),total_max],'nominal_mass_g':sum(nominal.values()),'frame_results':frames,'single_foot_release_geometry':release,'ground_triangle_projection_mm2':areas,'whole_weight_on_one_foot_scale':{'upper_vertical_N':g_load,'rear_average_pressure_MPa':rear_pressure,'front_knee_gravity_lever_max_mm':lever,'front_knee_torque_upper_Nm':g_load*lever/1000,'note':'No servo continuous capacity or PLA allowable stress is assumed.'}}
(folder/'过程08_质量与支撑更新.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('mass',result['total_mass_interval_g'],'nom',result['nominal_mass_g'],'raised',frames['40'],'rear',release)
print(result['whole_weight_on_one_foot_scale'])

