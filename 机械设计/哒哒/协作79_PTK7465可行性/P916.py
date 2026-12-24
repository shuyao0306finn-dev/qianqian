from pathlib import Path
exec(Path('P530.py').read_text(encoding='utf-8-sig').split('out={}')[0])
from mathutils import Vector,Matrix
D=bpy.data.objects
def box(tag,lo,hi):
 a=Vector(lo);b=Vector(hi)
 bpy.ops.mesh.primitive_cube_add(size=1,location=(a+b)/2);o=bpy.context.object;o.dimensions=b-a
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.name=tag;return o
def drill(x,y,z,h):
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.8,depth=h,location=(x,y,z+h*.5));return bpy.context.object
def combine(o,q,op='UNION'):
 bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=o;o.select_set(True)
 m=o.modifiers.new('P909','BOOLEAN');m.solver='EXACT';m.operation=op;m.object=q
 bpy.ops.object.modifier_apply(modifier=m.name);bpy.data.objects.remove(q,do_unlink=True)
def measurePart(o):
 b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world);r=measure(b);v=set(b.verts);islands=[]
 while v:
  q=[v.pop()];n=0
  while q:
   w=q.pop();n+=1
   for e in w.link_edges:
    p=e.other_vert(w)
    if p in v:v.remove(p);q.append(p)
  islands.append(n)
 r['islands']=islands;b.free();return r
o=D["P300_Joined"]
r=[measurePart(o)]
combine(o,box('old',(-3.21,42.8,39.85),(3.21,48.25,49.01)),'DIFFERENCE')
r.append(measurePart(o))
combine(o,box('stop',(8.3,44.1,27.28),(11.5,46.5,48.55)))
r.append(measurePart(o))
Path("P916.json").write_text(json.dumps(r))
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath('//P916_承接孔及稳压板维护通道.blend'),compress=True)
