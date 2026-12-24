import bpy,json,numpy as np
from pathlib import Path
D=bpy.data.objects
C=next(c for c in bpy.data.collections if c.name.startswith('P1275'))
D['P1275_插头假设'].location=(-13,-32,79)
D['P1275_出线R'].hide_render=True
D['P1275_出线R'].hide_set(True)
a=json.loads(Path('P1285.json').read_text())
for j,pts in enumerate(a):
 c=bpy.data.curves.new('P1289 line','CURVE');c.dimensions='3D';c.bevel_depth=1.8;c.bevel_resolution=3;c.use_fill_caps=True
 sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
 sp.points.foreach_set('co',np.c_[pts,np.ones(len(pts))].astype('f').ravel())
 o=bpy.data.objects.new('P1289_输出线束试排_'+str(j),c);C.objects.link(o);o.parent=D['P20_BodyPose']
 mat=bpy.data.materials.new('试排');mat.diffuse_color=(1,.38,.03,1);c.materials.append(mat);o.color=mat.diffuse_color
 o['说明']='直径3.6 mm试排。磁环内绕组、配对端、输入未建。'
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(Path('P1289_好盈输出试排_非打印.blend').resolve()),copy=True)
s=Path('P1276.svg').read_text(encoding='utf-8-sig').replace('x="-38" y="-16.5"','x="-21" y="-34.5"').replace('x="234" y="432"','x="387" y="594"').replace(' M23.5 -7h5','').replace('橙色仅表示两端短出线空间','橙色为输出线束试排及左端输入预留').replace('虚线为旧卷线位置','虚线为旧卷线位置').replace('x="54" y="560"','x="54" y="557"')
lines=''.join('<polyline fill="none" stroke="#ec8536" stroke-width="3.6" points="'+' '.join('%.2f,%.2f'%(x,y)for x,y,z in pts[::5])+'"/>'for pts in a)
Path('P1289.svg').write_text(s.replace('</g>\n<g font-size="18"',lines+'</g>\n<g font-size="18"'),encoding='utf8')
