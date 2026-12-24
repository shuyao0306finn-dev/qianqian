import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;D=bpy.data.objects;s.frame_set(1)
d=json.loads(Path('P701.json').read_text());X=d['X']
hs=[D['P20_Hip_'+str(i)]for i in range(4)];ks=[D[('P20_Knee_'if i<2 else 'P59_Knee_')+str(i)]for i in range(4)]
body=D['P20_BodyPose'];qs=[o.rotation_quaternion.copy()for o in hs+ks]
assert all((a.matrix_world.translation-Vector(p)).length<.001 for a,p in zip(hs+ks,d['hp']+d['kp']))

for o in hs+ks+[body]:o.animation_data_clear()
for m in list(s.timeline_markers):s.timeline_markers.remove(m)
s.frame_start=1;s.frame_end=len(X);s.render.fps=62
for j,label in enumerate(['短步']):
 for k,name in [(0,'移重'),(32,'后2'),(74,'分载A'),(86,'前1'),(128,'换侧'),(160,'后3'),(202,'分载B'),(214,'前0'),(256,'回正')]:
  s.timeline_markers.new(label+' '+name,frame=j*288+k+1)
for f,x in enumerate(X,1):
 body.location=x[:3];v=Vector(x[3:6]);body.rotation_quaternion=Quaternion(v.normalized(),v.length) if v.length else Quaternion((1,0,0,0))
 body.keyframe_insert(data_path='location',frame=f)
 for j,o in enumerate(hs+ks):o.rotation_quaternion=qs[j]@Quaternion((0,0,1),x[6+j])
 for o in hs+ks+[body]:o.keyframe_insert(data_path='rotation_quaternion',frame=f)
for o in hs+ks+[body]:
 for c in o.animation_data.action.fcurves:
  for p in c.keyframe_points:p.interpolation='LINEAR'
s['P715_scope']='Target poses only; no compliance response, 2 mm. Force distribution not guaranteed.'
s.frame_set(1);s.render.filepath=bpy.path.abspath('//P715_preview.png')
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath('//P715_双毫米短步核查.blend'),compress=True)
err=0;ends=[]
for f,x in enumerate(X,1):
 s.frame_set(f);v=Vector(x[3:6]);B=Quaternion(v.normalized(),v.length).to_matrix() if v.length else Matrix.Identity(3)
 for j,a in enumerate(hs):
  h=Vector(d['hp'][j]);k=Vector(d['kp'][j]);H=Matrix.Rotation(x[6+j],3,'Z')
  for o,q in [(a,h),(ks[j],h+H@(k-h))]:
   err=max(err,(o.matrix_world.translation-(B@q+Vector(x[:3]))).length)
 if (f-1)%288==0:ends.append(list(body.location))
Path('P715.json').write_text(json.dumps(dict(axes_mm=err,ends=ends)))
assert err<.001




for frame in [1,54,108,145,182,236,289]:
 s.frame_set(frame)
 s.render.filepath=bpy.path.abspath('//P715_frames/'+str(frame)+'.png')
 bpy.ops.render.render(write_still=True)
