from pathlib import Path
exec(Path("P1071.py").read_text(encoding="utf-8-sig").split("r={}")[0])
body=D["P20_BodyPose"];parts=[]
def union(o,b,op='UNION'):
 u=make(b,'tool')
 mod=o.modifiers.new('join','BOOLEAN');mod.operation=op;mod.solver='EXACT';mod.object=u
 bpy.context.view_layer.objects.active=o
 bpy.ops.object.modifier_apply(modifier=mod.name)
 bpy.data.objects.remove(u,do_unlink=True)
for i in range(4):
 for sign in (-1,1):
  x,y=slot(i,sign);rear=i>=2 and sign==1
  xx=x+(6.4*np.sign(x) if rear else 0)
  start=ts['P300_Joined'].ray_cast((xx,y,51),(0,0,-1),30)[0].z-.5
  o=D['A82_Post%d_%d'%(i,sign)]
  if rear:union(o,box(((xx+x)/2,y,50.35),(9.45,3.35,3.75)))
  union(o,cyl((xx,y,(start+51)/2),1.6,51-start))
  union(o,cyl((x,y,51.4),.8,6),'DIFFERENCE')
  parts.append(o)
exec(Path("P530.py").read_text(encoding="utf-8-sig").split("out={}")[0])
out={}
for o in parts:
 b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world)
 t=tree(o);out[o.name]=[measure(b),[k for k,v in ts.items()if t.overlap(v) and not k.startswith("A82_")]]
put('P1094',out)
s.name='P1094 | 协作82装配复核'
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'P1094_髋座后足与线区复核.blend'),compress=True)
