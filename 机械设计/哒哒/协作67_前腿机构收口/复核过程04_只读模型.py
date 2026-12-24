"""Read-only model verification for the manually edited Blender v67 candidate.

Open Crab_67_FrontJoint.blend with Blender 4.2 and run this file.
The checks evaluate copies, temporary Boolean results and temporary poses in
memory. They write JSON measurements in the mechanical role's directory.
They do not save a Blender file or export printable models.
"""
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

import numpy as np
scene=bpy.context.scene
scene.frame_set(1)
names=('A67_P_HipAxis_Conditional','A67_P_KneeAxis_Model','A67_P_UpperLink','A67_P_DistalClaw','A67_P_DistalServo')
hip,knee,link,claw,servo=[objects[n] for n in names]
def exact_distance(a,b):
    left,right=world_bmesh(a),world_bmesh(b)
    try:
        lt,rt=BVHTree.FromBMesh(left),BVHTree.FromBMesh(right)
        if lt.overlap(rt):
            volume=intersection(a,b)
            if volume>1e-6: return 0.,volume
        best=float('inf')
        for points,tree in ((left,rt),(right,lt)):
            for v in points.verts:
                entry=tree.find_nearest(v.co)
                if entry[3] is not None: best=min(best,entry[3])
        edges=np.array([[tuple(v.co) for v in e.verts] for e in right.edges])
        if len(edges):
            low=np.min(edges,axis=1)
            high=np.max(edges,axis=1)
            for edge in left.edges:
                p,q=(np.array(v.co) for v in edge.verts)
                lo,hi=np.minimum(p,q)-best,np.maximum(p,q)+best
                valid=np.flatnonzero(np.all((low<=hi)&(high>=lo),axis=1))
                if not len(valid): continue
                x,y=edges[valid,0],edges[valid,1]
                u=q-p;v=y-x;w=p-x
                aa=u@u;bb=v@u;cc=np.sum(v*v,axis=1)
                dd=w@u;ee=np.sum(v*w,axis=1)
                det=aa*cc-bb*bb
                with np.errstate(divide='ignore',invalid='ignore'):
                    s=(bb*ee-cc*dd)/det
                    t=(aa*ee-bb*dd)/det
                accept=(det>1e-20)&(s>=0)&(s<=1)&(t>=0)&(t<=1)
                if np.any(accept):
                    value=np.linalg.norm(w[accept]+s[accept,None]*u-t[accept,None]*v[accept],axis=1)
                    best=min(best,float(np.min(value)))
        return best,0.
    finally:
        left.free();right.free()
def measure_gap(name1,name2):
    gap,volume=exact_distance(objects[name1],objects[name2])
    return {'mesh_distance_mm':round(gap,6),'intersect_mm3':round(volume,6)}
rig={}
for x in (hip,knee,link,claw,servo):
    rig[x.name]={'type':x.type,'parent':x.parent.name if x.parent else None,'rotation_mode':x.rotation_mode,'origin_XYZ_mm':pretty(x.matrix_world.translation)}
static_pairs=[(link.name,n) for n in ('01_LowerBelly_Black','02_UpperShell_Orange','03_Upper_Deck_Tray_Printable','HW_11_MG90S_Hip_FL_PosX','A67_P_DistalServo','A67_P_DistalClaw')]
statics={a+' | '+b:measure_gap(a,b) for a,b in static_pairs}
active=[x for x in objects if x.type=='MESH' and not x.hide_render and x.name!='StudioFloor']
moving=(link,claw,servo)
samples=[]
hip_base=hip.matrix_world.translation.copy()
knee_base=knee.matrix_world.translation.copy()
axis_base=(knee.matrix_world.to_3x3()@Vector((0,0,1))).normalized()
length0=(knee_base-hip_base).length
worst_length=0.
worst_fixed_axis=0.
def boxes_overlap(a,b):
    lo1,hi1=bounds(a);lo2,hi2=bounds(b)
    return all(min(hi1[i],hi2[i])>max(lo1[i],lo2[i]) for i in range(3))
test_frames=sorted(set([1,40,80,120,160]+list(range(1,161,4))))
for frame in test_frames:
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    axis=(knee.matrix_world.to_3x3()@Vector((0,0,1))).normalized()
    # Hip rotation transports the knee axis. Remove it to check pitch really uses
    # a fixed knee axis.
    transported=hip.matrix_world.to_3x3().inverted()@axis
    worst_fixed_axis=max(worst_fixed_axis,(transported-axis_base).length)
    axis_length=(knee.matrix_world.translation-hip.matrix_world.translation).length
    worst_length=max(worst_length,abs(axis_length-length0))
    intersections={}
    already=set()
    for a in moving:
        for b in active:
            key=tuple(sorted((a.name,b.name)))
            if a==b or key in already or {a.name,b.name}=={claw.name,servo.name}: continue
            already.add(key)
            if not boxes_overlap(a,b): continue
            value=intersection(a,b)
            if value>.0005: intersections[' | '.join(key)]=round(value,6)
    samples.append({'frame':frame,'hip_z_deg':round(math.degrees(hip.rotation_euler.z),5),'min_foot_Z_mm':round(min(v.z for v in coords(claw)),6),'overlaps_above_0p0005_mm3':intersections})
scene.frame_set(1)
topos={}
for x in (link,objects['04f_Femur_Revised_MinusX']):
    b=world_bmesh(x)
    topos[x.name]={'volume_mm3':round(b.calc_volume(signed=True),5),'nonmanifold_edges':sum(not e.is_manifold for e in b.edges),'degenerate_faces':sum(face.calc_area()<1e-8 for face in b.faces)}
    b.free()
report={'source_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'scene_unit_m_per_unit':scene.unit_settings.scale_length,'rig':rig,'fixed_hip_knee_distance_mm':round(length0,7),'maximum_fixed_distance_drift_mm':round(worst_length,7),'maximum_transported_axis_unit_vector_drift':worst_fixed_axis,'static_gaps':statics,'sampled_animation':samples,'mesh_topology':topos,'scope':'First +X leg only. Hip origin is conditional on unmeasured output-axis offset. Native saved keyframes and children are evaluated in one file. Intersections are static samples. No physical friction, load, calibration or full machine movement has been validated.'}
(folder/'过程04_关节链与姿态复核.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('distance',length0,'drift',worst_length,'knee axis drift',worst_fixed_axis)
print('statics',statics)
print('topology',topos)
print('bad frames', [row for row in samples if row['overlaps_above_0p0005_mm3']])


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
import numpy as np
def exact_distance(a,b):
    left,right=world_bmesh(a),world_bmesh(b)
    try:
        lt,rt=BVHTree.FromBMesh(left),BVHTree.FromBMesh(right)
        if lt.overlap(rt):
            volume=intersection(a,b)
            if volume>1e-6: return 0.,volume
        best=float('inf')
        for points,tree in ((left,rt),(right,lt)):
            for v in points.verts:
                entry=tree.find_nearest(v.co)
                if entry[3] is not None: best=min(best,entry[3])
        edges=np.array([[tuple(v.co) for v in e.verts] for e in right.edges])
        if len(edges):
            low=np.min(edges,axis=1)
            high=np.max(edges,axis=1)
            for edge in left.edges:
                p,q=(np.array(v.co) for v in edge.verts)
                lo,hi=np.minimum(p,q)-best,np.maximum(p,q)+best
                valid=np.flatnonzero(np.all((low<=hi)&(high>=lo),axis=1))
                if not len(valid): continue
                x,y=edges[valid,0],edges[valid,1]
                u=q-p;v=y-x;w=p-x
                aa=u@u;bb=v@u;cc=np.sum(v*v,axis=1)
                dd=w@u;ee=np.sum(v*w,axis=1)
                det=aa*cc-bb*bb
                with np.errstate(divide='ignore',invalid='ignore'):
                    s=(bb*ee-cc*dd)/det
                    t=(aa*ee-bb*dd)/det
                accept=(det>1e-20)&(s>=0)&(s<=1)&(t>=0)&(t<=1)
                if np.any(accept):
                    value=np.linalg.norm(w[accept]+s[accept,None]*u-t[accept,None]*v[accept],axis=1)
                    best=min(best,float(np.min(value)))
        return best,0.
    finally:
        left.free();right.free()

scene=bpy.context.scene
scene.frame_set(1)
hip=objects['A67_P_HipAxis_Conditional'];knee=objects['A67_P_KneeAxis_Model']
link=objects['A67_P_UpperLink'];claw=objects['A67_P_DistalClaw'];servo=objects['A67_P_DistalServo']
hp=hip.matrix_world.translation.copy()
kp=knee.matrix_world.translation.copy()
q0=knee.rotation_quaternion.copy()
hip0=hip.rotation_euler.copy()
axis=(knee.matrix_world.to_3x3()@Vector((0,0,1))).normalized()
static_names=[
'01_LowerBelly_Black','02_UpperShell_Orange','03_Upper_Deck_Tray_Printable',
'HW_11_MG90S_Hip_FL_PosX','HW_02_Battery_2S','HW_01_OLED_17009',
'HW_03_DFR0753_Power','HW_04_DFR0753_Logic','HW_08_ESP32_S3','HW_09_ESP32_S2',
'04d_Femur_RearLeft_Black','06b_RearLeg_Left_Teardrop_Orange']
def conservative_gap(a,b):
    amin,amax=bounds(a);bmin,bmax=bounds(b)
    axes=[max(0,bmin[i]-amax[i],amin[i]-bmax[i]) for i in range(3)]
    boxgap=math.sqrt(sum(v*v for v in axes))
    if boxgap>2:
        return boxgap,0.,'bounding_box_lower_bound'
    d,v=exact_distance(a,b)
    return d,v,'mesh_distance'
cases=[]
for joint,low,high in [('hip',-10.,10.),('knee',0.,10.)]:
    movers=[link,claw,servo] if joint=='hip' else [claw,servo]
    target_names=static_names+([link.name] if joint=='knee' else [])
    leaves=[]
    evaluations=0
    for mover in movers:
        radii=max(((point-hp) if joint=='hip' else (point-kp)).length for point in coords(mover))
        for target_name in target_names:
            target=objects[target_name]
            queue=[(low,high,0)]
            while queue:
                a,b,depth=queue.pop()
                degree=(a+b)/2
                if joint=='hip':
                    hip.rotation_euler.z=math.radians(degree)
                else:
                    from mathutils import Quaternion
                    knee.rotation_quaternion=q0@Quaternion((0,0,1),math.radians(degree))
                bpy.context.view_layer.update()
                d,v,method=conservative_gap(mover,target)
                slack=2*radii*math.sin(math.radians((b-a)/4))
                lower=d-slack-0.0001
                evaluations+=1
                if lower>0 or v>0.0005 or depth>=12:
                    leaves.append({'mover':mover.name,'target':target_name,'range_deg':[a,b],'mid_distance_or_box_lower_mm':round(d,6),'method':method,'displacement_bound_mm':round(slack,6),'signed_clearance_lower_mm':round(lower,6),'intersection_mm3':round(v,6),'status':'separated' if lower>0 else ('intersecting' if v>0.0005 else 'unresolved')})
                else:
                    queue.extend([(a,degree,depth+1),(degree,b,depth+1)])
            if joint=='hip':hip.rotation_euler=hip0
            else:knee.rotation_quaternion=q0
            bpy.context.view_layer.update()
    worst=min(leaves,key=lambda row:row['signed_clearance_lower_mm'])
    cases.append({'joint':joint,'range_deg':[low,high],'adaptive_evaluations':evaluations,'interval_count':len(leaves),'minimum_interval_clearance_lower_bound_mm':worst['signed_clearance_lower_mm'],'worst_interval':worst,'positive_clearance_for_listed_pairs':all(row['status']=='separated' for row in leaves),'intervals':leaves})
scene.frame_set(1)
# Exact minimum Z of each saved claw vertex over a fixed-axis 0..10 degree pitch.
tlo,thi=0.,math.radians(10.)
bottom=1e6
for point in coords(claw):
    radial=point-kp
    parallel=axis*radial.dot(axis)
    perpendicular=radial-parallel
    A=perpendicular.z;B=axis.cross(radial).z;C=kp.z+parallel.z
    angles=[tlo,thi]
    phase=math.atan2(B,A)
    for turn in range(-2,3):
        a=phase+math.pi+turn*2*math.pi
        if tlo<=a<=thi: angles.append(a)
    bottom=min(bottom,min(C+A*math.cos(a)+B*math.sin(a) for a in angles))
result={'model_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'scope':'Conditional first +X leg, saved geometry. Assumes current approximate hardware, rigid bodies and exact nominal axes. Checks the listed fixed targets and the same-side upper link. Both axes are examined separately, not all joint combinations. Hip sweep is a clearance trial on a horizontal plane, with no planted-foot no-slip constraint or whole-body balance claim.','fixed_targets':static_names,'cases':cases,'exact_claw_minimum_Z_over_0to10_deg_mm':round(bottom,8),'ground_tolerance_mm':0.002}
(folder/'过程04_连续间隙与地面.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({**result, 'cases':[{k:v for k,v in row.items() if k!='intervals'} for row in cases]},ensure_ascii=False))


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

import numpy as np
scene=bpy.context.scene
scene.frame_set(1)
prior_path=folder/'现装配质量与三足几何预算.json'
prior=json.loads(prior_path.read_text(encoding='utf-8'))
mass=prior['mass_sources']
mapped={'04b_Femur_FrontLeft_Black':'A67_P_UpperLink','05a_FrontClaw_Left_Planted_Orange':'A67_P_DistalClaw','HW_KneeServo_05a_FrontClaw_Left_Planted_Orange':'A67_P_DistalServo'}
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
for old,new in mapped.items():
 mass[new]=mass.pop(old)
 if old.startswith(('04b','05a')):
  center,v=centroid_volume(objects[new])
  mass[new]['center_XYZ_mm']=pretty(center)
  mass[new]['mass_g']=[v*.0005,v*.00124]
  mass[new]['source']='Current saved mesh centroid and volume, effective PLA 0.50–1.24 g/cm³ as previous unmeasured interval.'
 else:
  mass[new]['center_XYZ_mm']=pretty(average(coords(objects[new])))
horn_old='HW_KneeServo_05a_FrontClaw_Left_Planted_Orange_horn_mounting_hardware'
mass['A67_P_DistalHardware_Estimated']=mass.pop(horn_old)
mass['A67_P_DistalHardware_Estimated']['center_XYZ_mm']=pretty(objects['A67_P_KneeAxis_Model'].matrix_world.translation)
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
result={'model_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'scope':'Current first-leg geometry and saved frames, reusing previous individual mass intervals but recomputing moved centroids. Equivalent missing hardware clusters remain assumed. Sole shape projection only, no measured friction, compliance, execution, full eight-axis assembly or reachable body shift. The single-foot whole-weight force is an intentionally conservative scale, not solved actual three-foot reactions.','mass_sources':mass,'total_mass_interval_g':[sum(r['mass_g'][0] for r in mass.values()),total_max],'nominal_mass_g':sum(nominal.values()),'frame_results':frames,'single_foot_release_geometry':release,'ground_triangle_projection_mm2':areas,'whole_weight_on_one_foot_scale':{'upper_vertical_N':g_load,'rear_average_pressure_MPa':rear_pressure,'front_knee_gravity_lever_max_mm':lever,'front_knee_torque_upper_Nm':g_load*lever/1000,'note':'No servo continuous capacity or PLA allowable stress is assumed.'}}
(folder/'过程04_质量支撑与载荷尺度.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('mass',result['total_mass_interval_g'],'nom',result['nominal_mass_g'],'raised',frames['40'],'rear',release)
print(result['whole_weight_on_one_foot_scale'])

