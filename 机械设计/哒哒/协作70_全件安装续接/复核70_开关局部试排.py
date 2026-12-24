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

out=root/'机械设计/哒哒/协作70_全件安装续接'
names=['E08_NKK_switch_body','E09_NKK_terminal_sleeves','E17_NKK_flange_ENVELOPE','E18_NKK_rocker_ENVELOPE']
base={n:objects[n].location.copy()for n in names}
trials=[]
for dy in [0,1,2,3,4,4.5,5,5.5,6]:
 for dz in range(-3,4):
  rows=[]
  for n in names:
   o=objects[n];o.location=base[n]+Vector((0,dy,dz));bpy.context.view_layer.update()
   for target in ['02_UpperShell_Orange','01_LowerBelly_Black']:
    v=intersection(o,objects[target])
    if v>.001:rows.append({'part':n,'target':target,'volume_mm3':v})
  trials.append({'delta_YZ_mm':[dy,dz],'hits':rows})
res={'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'scope':'Local translation trials of conservative switch envelope, not exact switch profile or global infeasibility proof. No CAD saved.','trials':trials}
(out/'过程08_开关局部试排.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf8')
print('trials',len(trials),'clear',sum(not r['hits']for r in trials),'dy5_z0',[r for r in trials if r['delta_YZ_mm']==[5,0]])

