import bpy,numpy as np
from pathlib import Path
from mathutils import Vector
D=bpy.data.objects;body=D['P20_BodyPose']
for o in list(bpy.context.scene.objects):
 if o.name.startswith(('S71_Upper','P1302_band','P1302_lock')):
  o.hide_render=True;o.hide_set(True)
D['P1275_UBEC 43x17x7'].location=(2,-13,93)
R=np.load('P1313.npy')
for j,n in enumerate(['P1302_VIN_0','P1302_VIN_1','P1289_输出线束试排_0']):
 o=D[n];o.data.splines.clear()
 sp=o.data.splines.new('POLY');sp.points.add(100)
 sp.points.foreach_set('co',np.c_[R[j,-1],np.ones(101)].astype('f').ravel())
o=D['E11_MINI297_fuse_in_holder']
o.matrix_world.translation+=body.matrix_world.to_3x3()@Vector((0,0,13))
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(Path('P1314_开盖让位末姿_非打印.blend').resolve()),copy=True)
exec(Path('P1303.py').read_text(encoding='utf-8-sig').replace("startswith('P1302')","startswith(('P1302','E11','P1275_UBEC','P1289_输出线束试排_0'))").replace('[-23,-13,83],[10.9,4.1,19.9]','[-23,-13,79.5],[11,4.1,13]').replace('P1303.json','P1314.json'))

