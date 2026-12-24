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
 print(o.name,round(after['vol']-before['vol'],3),after["short"],after['open'],after['zero'],after['selfhits'],after['islands'][:6],flush=True)
r={}
names=['P316_Rear_2','P316_Rear_3']
with bpy.data.libraries.load(str(next(Path.cwd().glob('P916*.blend')))) as (f,t):t.meshes=[D[k].data.name for k in names]
for name,m in zip(names,t.meshes):D[name].data=m
for i in (2,3):
 h,sf,c,R=axes(i);n=Vector(R[:,2]);o=D['P316_Rear_%d'%i]
 old=o.data
 for j in [3,1,4,2,5,6,7,8,9]:
  o.data=old.copy()
  for rad,start,end,op in [(3.35+j*.06,8.1+j*.05,13.56+j*.09,'UNION'),(1.84,7,18,'DIFFERENCE')]:
   bpy.ops.mesh.primitive_cylinder_add(vertices=59+j,radius=rad,depth=end-start,location=Vector(c)+n*((start+end)*.5))
   q=bpy.context.object;q.rotation_euler=(n.to_track_quat('Z','Y')@__import__('mathutils').Quaternion((0,0,1),.019+j*.023)).to_euler()
   if op=='UNION':ring=q
   else:
    combine(ring,q,op)
    action(o,ring,'UNION')
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=2.16,depth=11,location=Vector(c)+n*12.5)
    q=bpy.context.object;q.rotation_euler=n.to_track_quat('Z','Y').to_euler();action(o,q,'DIFFERENCE')
  b=bmesh.new();b.from_mesh(o.data);bmesh.ops.dissolve_degenerate(b,dist=.00004,edges=list(b.edges));b.normal_update();b.to_mesh(o.data);b.free();o.data.update()
  r[o.name].append([{},measurePart(o)])
  v=r[o.name][-1][1]
  if not any(v[k] for k in ['short','zero','selfhits','open','winding']) and len(v['islands'])==1:break
 else:raise ValueError(o.name)
o=D['P300_Joined']
for i in (2,3):
 h,sf,c,R=axes(i);n=Vector(R[:,2]);t=geo(o);ds=[]
 for j in range(128):
  w=j*math.pi/64
  p=Vector(c+R@np.array([3.25*math.cos(w),3.25*math.sin(w),1.63]));d=[]
  for _ in range(6):
   q=t.ray_cast(p,n,75)[0]
   if q==None:break
   p=q+n*.002;d.append(round((q-Vector(c)).dot(n),3))
  ds.append(d)
 print('shell',i,set(len(d)for d in ds),min(ds),max(ds))
 bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=2.4,depth=18,location=Vector(c)+n*23)
 q=bpy.context.object;q.rotation_euler=n.to_track_quat('Z','Y').to_euler();action(o,q,'DIFFERENCE')
Path('P966.json').write_text(json.dumps(r))
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath('//P966_四膝检修环内收.blend'),compress=True)
