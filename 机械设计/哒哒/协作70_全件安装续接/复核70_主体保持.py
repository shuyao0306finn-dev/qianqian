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

scene=bpy.context.scene
names=['01_LowerBelly_Black','02_UpperShell_Orange','03_Upper_Deck_Tray_Printable','Visual_OLED_Screen_Glass','Visual_OLED_Eyes_Preview','06a_RearLeg_Right_Teardrop_Orange','06b_RearLeg_Left_Teardrop_Orange','A67_P_HipAxis_Conditional','A67_P_KneeAxis_Model','A67_P_UpperLink','A67_P_DistalClaw','A67_P_DistalServo']
data={}
for n in names:
 o=objects[n]
 data[n]={'mesh':hashlib.sha256(json.dumps({'v':[list(v.co)for v in o.data.vertices],'p':[list(p.vertices)for p in o.data.polygons]}).encode()).hexdigest()if o.type=='MESH'else None,'parent':o.parent.name if o.parent else None,'frames':{}}
for f in [1,40,80,120,160]:
 scene.frame_set(f);bpy.context.view_layer.update()
 for n in names:data[n]['frames'][str(f)]=[list(r)for r in objects[n].matrix_world]

out=root/'机械设计/哒哒/协作70_全件安装续接'
ref=json.loads((out/'过程04_保护参考快照.json').read_text(encoding='utf8'))
rows={}
for n,d in data.items():
 r=ref['objects'][n]
 delta=max(abs(a-b)for f in d['frames']for row,srow in zip(d['frames'][f],r['frames'][f])for a,b in zip(row,srow))
 rows[n]={'mesh_same':d['mesh']==r['mesh'],'max_matrix_difference_5_frames':delta,'parent_same':d['parent']==r['parent']}
scene.frame_set(1)
o=objects['03_Upper_Deck_Tray_Printable'];bm=world_bmesh(o);topo={'vertices':len(bm.verts),'faces':len(bm.faces),'non_manifold_edges':sum(not e.is_manifold for e in bm.edges),'volume_mm3':bm.calc_volume()};bm.free()
res={'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'reference_sha256':ref['source_sha256'],'objects':rows,'tray_topology':topo,'max_upper_Z_mm':bounds(objects['02_UpperShell_Orange'])[1][2]}
(out/'过程08_主体与首腿保持.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf8')
print(res)

