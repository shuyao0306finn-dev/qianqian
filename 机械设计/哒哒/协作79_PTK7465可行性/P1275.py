from pathlib import Path
exec(Path('P1273.py').read_text(encoding='utf-8-sig').split('  p=[]')[0]+'  break')
from mathutils import Matrix
D=bpy.data.objects
body=D['P20_BodyPose']
for i,t in zip([4,5],[m,n]):
 o=D['A82_卷线示意_'+str(i)]
 assert not o.animation_data
 M=B@o.matrix_world
 v=np.array([M@Vector(k) for k in o.bound_box])
 C=Vector((v.min(0)+v.max(0))/2)
 R=Matrix.Rotation(1.57079632679,4,'Z') if i==5 else Matrix.Identity(4)
 o.matrix_world=body.matrix_world@Matrix.Translation(Vector(t[:3]))@R@Matrix.Translation(-C)@M
 bpy.context.view_layer.update()
 v=np.array([B@o.matrix_world@Vector(k) for k in o.bound_box])
 assert np.max(abs(v-t[:3])-np.array(t[3:])/2)<.001
coll=bpy.data.collections.new('P1275 | 6V 检查占位 非打印件')
bpy.context.scene.collection.children.link(coll)
info=[('UBEC 43x17x7',a,(.02,.25,.83)),('磁环假设',[6,-24,74,9,16,16],(.02,.6,.27)),('插头假设',[-30,-14,80,16,5,4],(.45,.1,.65)),('出线L',[-24.5,-7,81,10,6,4],(.9,.24,.03)),('出线R',[26,-7,81,5,6,4],(.9,.24,.03))]
for i,(k,t,col) in enumerate(info):
 for _,r,_ in info[:i]:
  assert np.max(abs(np.array(t[:3])-r[:3])-(np.array(t[3:])+r[3:])/2)>=0
 if i in [1,2]:assert fit(t)
 mesh=bpy.data.meshes.new(k);mesh.from_pydata([np.array(s)*t[3:]/2 for s in itertools.product([-1,1],repeat=3)],[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
 o=bpy.data.objects.new('P1275_'+k,mesh);coll.objects.link(o);o.parent=body;o.location=t[:3];o.color=(*col,1)
 mat=bpy.data.materials.new(k);mat.diffuse_color=o.color;mesh.materials.append(mat)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(Path('P1275_好盈3A空间核对_非打印.blend').resolve()),copy=True)
