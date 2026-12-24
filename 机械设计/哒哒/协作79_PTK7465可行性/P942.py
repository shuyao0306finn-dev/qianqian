from pathlib import Path
exec(Path('P893.py').read_text(encoding='utf-8-sig').split('auditdata={}')[0])
import numpy as np
def pts(o):return np.array([list(o.matrix_world@v.co)for v in o.data.vertices])
def axes(i):
 h=next(o for o in obs if 'HornPlan' in o.name and o.name.endswith(str(i)))
 shaft=D['P20_PTK_%d_SHAFT'%i]
 p=pts(h);c=pts(shaft).mean(0);a=p[:42];b=p[42:];n=b.mean(0)-a.mean(0);n/=np.linalg.norm(n)
 if np.dot(n,p.mean(0)-pts(D['P20_PTK_%d_BODY'%i]).mean(0))<0:n=-n
 u=p.mean(0)-c;u-=n*np.dot(n,u);u/=np.linalg.norm(u)
 return h,shaft,c,np.array([u,np.cross(n,u),n]).T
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

def action(o,q,op='UNION'):
 before=measurePart(o);combine(o,q,op);after=measurePart(o)
 r.setdefault(o.name,[]).append([before,after])
 print(o.name,round(after['vol']-before['vol'],3),after['open'],after['zero'],after['selfhits'],after['islands'][:6],flush=True)
r={}
names=['P316_Rear_2','P316_Rear_3']
with bpy.data.libraries.load(str(next(Path.cwd().glob('P916*.blend')))) as (f,t):t.meshes=[D[k].data.name for k in names]
for name,m in zip(names,t.meshes):D[name].data=m
for i in (2,3):
 h,sf,c,R=axes(i);n=Vector(R[:,2]);o=D['P316_Rear_%d'%i]
 for rad,start,end,op in [(3.76,9.35,14.55,'UNION'),(2.2,7,18,'DIFFERENCE')]:
  bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=rad,depth=end-start,location=Vector(c)+n*((start+end)*.5))
  q=bpy.context.object;q.rotation_euler=n.to_track_quat('Z','Y').to_euler()
  action(o,q,op)
Path('P942.json').write_text(json.dumps(r))
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath('//P942_四膝检修与内侧限位.blend'),compress=True)
