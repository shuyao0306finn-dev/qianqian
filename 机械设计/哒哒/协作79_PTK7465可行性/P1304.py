import bpy,json,numpy as np
from pathlib import Path
from mathutils import Matrix,Vector
D=bpy.data.objects;C=next(c for c in bpy.data.collections if c.name.startswith('P1275'))
body=D['P20_BodyPose']
D['P1275_出线L'].hide_render=True;D['P1275_出线L'].hide_set(True)
def setup(o,col):
 mat=bpy.data.materials.new(o.name);mat.diffuse_color=(*col,1)
 o.data.materials.append(mat);o.color=mat.diffuse_color;o.parent=body
def cube(k,c,d,col=(.15,.53,.57)):
 bpy.ops.mesh.primitive_cube_add(size=1)
 o=bpy.context.object;o.name='P1302_'+k;setup(o,col);o.location=c
 o.data.transform(Matrix.Diagonal(Vector([*d,1])))
 bpy.context.view_layer.update();return o
def combine(o,t,op):
 mod=o.modifiers.new('test','BOOLEAN');mod.operation=op;mod.object=t;mod.solver='EXACT'
 bpy.context.view_layer.objects.active=o
 bpy.ops.object.modifier_apply(modifier=mod.name)
 bpy.data.objects.remove(t,do_unlink=True)
for j,pts in enumerate(json.loads(Path('P1297.json').read_text())):
 c=bpy.data.curves.new('VIN','CURVE');c.dimensions='3D';c.bevel_depth=1.45;c.bevel_resolution=4;c.use_fill_caps=True
 sp=c.splines.new('POLY');sp.points.add(len(pts)-1)
 sp.points.foreach_set('co',np.c_[pts,np.ones(len(pts))].astype('f').ravel())
 o=bpy.data.objects.new('P1302_VIN_'+str(j),c);C.objects.link(o);setup(o,[(.84,.06,.04),(.055,.055,.06)][j])
 o['说明']='线径上界试排，仅接E15占位面，非焊盘'
plate=cube('rail_shelf',[2,-7,76.6],[30,17,1.8])
combine(plate,cube('post',[10.8,-10.9,69.8],[3.6,5,12.7]),'UNION')
combine(plate,cube('access',[8,-6,76.5],[5,5,4]),'DIFFERENCE')
combine(plate,cube('recess',[-9,-7,75.6],[3.1,19,1.4]),'DIFFERENCE')
for i,x in enumerate([-9,14.6]):
 z=.6 if i==0 else 0
 band=cube('band'+str(i),[x,-7,80.1+z/2],[2.4,18.6,10.4-z],(.41,.25,.06))
 combine(band,cube('hole',[x,-7,80.1+z/2],[4,17,8.8-z]),'DIFFERENCE')
 cube('lock'+str(i),[x,.1,73.55+z],[3.6,3,3],(.41,.25,.06))
rail=D['C71_S2_RemovableRail']
import bmesh
def report(o):
 bm=bmesh.new();bm.from_mesh(o.data);print(o.name,bm.calc_volume(),sum(not e.is_manifold for e in bm.edges));bm.free()
report(plate);report(rail)
combine(rail,plate,'UNION')
report(rail)
rail.name='P1302_C71_S2_RemovableRail'
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(Path('P1304_输入与可拆支架试排.blend').resolve()),copy=True)

