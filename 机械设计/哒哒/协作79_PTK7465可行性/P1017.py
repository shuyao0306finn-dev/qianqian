from pathlib import Path
import bpy,json,math
from mathutils import Matrix,Vector,Quaternion
D=bpy.data.objects;s=bpy.context.scene
assert s.name.startswith('P1016')
hs=[D['P20_Hip_'+str(i)]for i in range(4)];ks=[D[('P20_Knee_'if i<2 else 'P59_Knee_')+str(i)]for i in range(4)]
body=D['P20_BodyPose']
d=json.loads(Path('P880.json').read_text());X=d['X'];frames=json.loads(Path('P1016time.json').read_text())['frames']
s.frame_set(1);qs=[o.rotation_quaternion.copy()for o in hs+ks];errs=[0,0];ends=[]
old=json.loads(Path('P995all.json').read_text())['parts']
assert all(k in s.objects for k in old)
for k,(f,x) in enumerate(zip(frames,X)):
 s.frame_set(int(f),subframe=f-int(f));v=Vector(x[3:6]);B=Quaternion(v.normalized(),v.length).to_matrix()if v.length else Matrix.Identity(3)
 for j,a in enumerate(hs):
  h=Vector(d['hp'][j]);p=Vector(d['kp'][j]);H=Matrix.Rotation(x[6+j],3,'Z')
  for o,q in [(a,h),(ks[j],h+H@(p-h))]:
   errs[0]=max(errs[0],(o.matrix_world.translation-(B@q+Vector(x[:3]))).length)
 for j,a in enumerate(hs+ks):
  r=qs[j]@Quaternion((0,0,1),x[j+6]);errs[1]=max(errs[1],(Vector(a.rotation_quaternion)-Vector(r)).length)
 if k%312==0:ends.append(list(body.location))
Path('P1017.json').write_text(json.dumps(dict(err=errs,end=ends,fps=s.render.fps,frames=s.frame_end,objects=len(old))))
for k in [0,58,197]:
 f=frames[k];s.frame_set(int(f),subframe=f-int(f));s.render.filepath=bpy.path.abspath(f'//P1017_{k}.png');bpy.ops.render.render(write_still=True)
