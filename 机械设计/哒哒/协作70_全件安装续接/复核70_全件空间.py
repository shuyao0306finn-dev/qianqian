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

from itertools import combinations
out=root/'机械设计/哒哒/协作70_全件安装续接'
ns=[o.name for o in objects if o.name.startswith('E') and not o.hide_get() and not o.hide_render]
targets=['01_LowerBelly_Black','02_UpperShell_Orange','03_Upper_Deck_Tray_Printable','HW_11_MG90S_Hip_FR_NegX','HW_11_MG90S_Hip_FL_PosX','HW_11_MG90S_Hip_RR_NegX','HW_11_MG90S_Hip_RL_PosX','A67_P_UpperLink','04f_Femur_Revised_MinusX','04c_Femur_RearRight_Black','04d_Femur_RearLeft_Black']
def touch(a,b):
 l,h=bounds(a);ll,hh=bounds(b);return all(min(h[i],hh[i])>max(l[i],ll[i]) for i in range(3))
pairs=[(n,t)for n in ns for t in targets]+list(combinations(ns,2))
rows=[]
for n,t in pairs:
 a,b=objects[n],objects[t]
 if not touch(a,b):continue
 v=intersection(a,b)
 intentional=(n.startswith('E10') and t.startswith('E11'))or(n.startswith('E08')and t.startswith('E09'))
 rows.append({'a':n,'b':t,'volume_mm3':v,'intentional':intentional})
print('HITS',[(r['a'],r['b'],round(r['volume_mm3'],5))for r in rows if r['volume_mm3']>.001 and not r['intentional']])
res={'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'scope':'Saved frame1 solid intersections; estimated envelopes remain estimated; no motion or mounting pass','parts':{n:{'location':pretty(objects[n].location),'rotation_deg':pretty(v*180/math.pi for v in objects[n].rotation_euler),'bounds':bounds(objects[n])}for n in ns},'tested_pairs':len(pairs),'aabb_narrow_pairs':rows}
(out/'过程08_全件空间检查.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf8')

