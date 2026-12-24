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
tray=D['P278_ServiceTray'];belly=D['P300_Joined'];objs=[tray,belly];r={o.name:[measurePart(o)] for o in objs}
for o in [belly]+[i for i in s.objects if i.visible_get() and i.name.startswith(('P289_5','P289_6'))]:
 b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world);a=measure(b)
 bmesh.ops.dissolve_degenerate(b,edges=list(b.edges),dist=.0001 if o==belly else .0005);b.normal_update();c=measure(b);r[o.name+'clean']=[a,c]
 b.transform(o.matrix_world.inverted());o.data=o.data.copy();b.to_mesh(o.data);o.data.update();b.free()
for o in list(s.objects):
 if o.name.startswith(('C71_Fuse_RearKeeper','F71_Fuse_M2x4_')) and o.visible_get():
  o.matrix_world=Matrix.Translation((0,-1.15,0))@o.matrix_world
f=box('FuseBoss',(-26.25,-1.35,55.8),(-19.75,2.05,75.3))
combine(f,drill(-23,.35,71.65,4),'DIFFERENCE')
combine(tray,f)
m=box('MotorBoss',(-2.94,18.66,48.22),(2.94,22.88,53.0))
combine(m,drill(0,20.8,49.72,3.6),'DIFFERENCE')
combine(belly,m)
b=bmesh.new();b.from_mesh(belly.data);b.transform(belly.matrix_world)
for _ in range(8):
 es=[e for e in b.edges if not e.is_manifold]
 if not es:break
 e=max(es,key=lambda e:e.calc_length());v,w=e.verts
 t=min((u for h in es for u in h.verts if u not in (v,w)),key=lambda u:(u.co-v.co).length+(u.co-w.co).length)
 assert abs((t.co-v.co).length+(t.co-w.co).length-e.calc_length())<1e-5
 _,q=bmesh.utils.edge_split(e,v,(t.co-v.co).length/e.calc_length());bmesh.ops.weld_verts(b,targetmap={q:t})
for _ in range(20):
 fs=[f for f in b.faces if f.calc_area()<1e-10]
 if not fs:break
 e=max(fs[0].edges,key=lambda e:e.calc_length())
 bmesh.ops.dissolve_edges(b,edges=[e],use_verts=False)
b.normal_update();b.transform(belly.matrix_world.inverted());b.to_mesh(belly.data);b.free();belly.data.update()
bpy.context.view_layer.update()
for o in objs:r[o.name].append(measurePart(o))
Path('P909.json').write_text(json.dumps(r))
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath('//P909_补齐保险座及动力稳压承接孔.blend'),compress=True)
