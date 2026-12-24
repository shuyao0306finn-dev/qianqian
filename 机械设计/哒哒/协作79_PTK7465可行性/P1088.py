from pathlib import Path
exec(Path("P1071.py").read_text(encoding="utf-8-sig").split("r={}")[0])
body=D['P20_BodyPose']
zones=rd('P1081zones')
aux=make(box(zones[0][:3],zones[0][3:]),'A82_Aux_OPTION',body,(.38,.15,.62,1))
for i,z in enumerate(zones[1:9]):
 o=D['A82_Slack'+str(i)];o.display_type='WIRE';o.hide_render=True
 a,b,c=np.argsort(z[3:])[::-1]
 cu=bpy.data.curves.new("slack","CURVE");cu.dimensions='3D';cu.bevel_depth=.75;cu.bevel_resolution=2
 for shift in [-1.5,0,1.5]:
  pts=[]
  for j in range(4):
   for th in np.linspace(-math.pi/2,math.pi/2,25):
    radius=6.75-1.5*(j//2)
    p=np.array(z[:3],float);p[c]+=shift;p[a]+=(-1)**j*(7+radius*math.cos(th));p[b]+=(-1)**j*radius*math.sin(th)
    pts.append((*p,1))
  sp=cu.splines.new('POLY');sp.points.add(len(pts)-1);sp.points.foreach_set("co",np.array(pts,dtype=np.float32).ravel())
 u=D.new('A82_卷线示意_'+str(i),cu);s.collection.objects.link(u);u.parent=body;u.matrix_parent_inverse=body.matrix_world.inverted();cu.materials.append(o.data.materials[0])
bpy.context.view_layer.update()
res={}
for n in [aux]+[o for o in s.objects if o.name.startswith('A82_Slack')]:
 t=tree(n)
 res[n.name]=[o.name for o in s.objects if o!=n and o.type=='MESH' and not o.name.startswith('Studio') and t.overlap(tree(o))]
put("P1088",res)
s.name='P1088 | 倾身与线区试排'
s['scope']='Review only. Loops are open storage samples, no endpoints. Auxiliary board envelope only.'
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'P1088_髋支承后足及分区复核.blend'),compress=True)
