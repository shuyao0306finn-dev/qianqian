from pathlib import Path
exec(Path("P1071.py").read_text(encoding="utf-8-sig").split("r={}")[0])
exec(Path("P1094.py").read_text(encoding="utf-8-sig").split('def union')[1].split('for i in range(4)')[0].join(['def union','']))
exec(Path('P530.py').read_text(encoding='utf-8-sig').split('out={}')[0])
r={}
for i in [2,3]:
 o=D['P289_'+str(i+3)];h=o.parent
 a=hp[i];sig=np.sign(a[0])
 union(o,box((sig*52,35.067,41),(7.66,5.22,7.13)),'DIFFERENCE')
 if i==3:
  src=D['P289_5'];b=bmesh.new();b.from_mesh(src.data)
  b.transform(o.matrix_world.inverted()@Matrix.Diagonal((-1,1,1,1))@src.matrix_world);bmesh.ops.reverse_faces(b,faces=list(b.faces));b.to_mesh(o.data);b.free();o.data.update()
 b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world);w=measure(b)
 left=set(b.verts);parts=[]
 while left:
  st=[left.pop()];cnt=0
  while st:
   u=st.pop();cnt+=1
   for e in u.link_edges:
    v=e.other_vert(u)
    if v in left:left.remove(v);st.append(v)
  parts.append(cnt)
 b.free();q=h.rotation_quaternion.copy();act=h.animation_data.action;h.animation_data.action=None;hit=[]
 for ang in np.arange(-8,8.01,.25):
  from mathutils import Quaternion
  h.rotation_quaternion=q@Quaternion((0,0,1),math.radians(ang));bpy.context.view_layer.update()
  if tree(o).overlap(ts['A82_Hip%d_0'%i]):hit.append(ang)
 h.animation_data.action=act;s.frame_set(1)
 r[i]=[w,parts,hit]
put('P1103',r)
s.frame_set(1)
from mathutils import Quaternion
hs=[D["P20_Hip_"+str(i)]for i in range(4)]
ks=[D[('P20_Knee_'if i<2 else 'P59_Knee_')+str(i)]for i in range(4)]
body=D["P20_BodyPose"]
qs=[o.rotation_quaternion.copy() for o in hs+ks]
X=np.load('../../../动作研究/迈迈/协作82/lean_1047_1.npz')['X']
put('P1105end',X[-1].tolist())
for i,aa in enumerate(rd("P348")):
 tilt=np.array([np.zeros(14).tolist()]+aa['tilt']);wave=np.array([o['pose'] for o in aa['wave']])
 path=np.vstack([tilt,np.tile(wave[1:],(3,1)),tilt[-2::-1]])
 start=675+i*720
 s.timeline_markers.new("挥钳 "+str(i),frame=start)
 for k,x in enumerate(path):
  frame=start+k*3
  for j,o in enumerate(hs+ks):
   o.rotation_quaternion=qs[j]@Quaternion((0,0,1),x[j+6]);o.keyframe_insert("rotation_quaternion",frame=frame)
  body.location=Vector(x[:3]+np.r_[X[-1,:2],0.]);v=Vector(x[3:6]);body.rotation_quaternion=Quaternion(v.normalized(),v.length) if v.length else Quaternion()
  body.keyframe_insert("location",frame=frame);body.keyframe_insert("rotation_quaternion",frame=frame)
for o in hs+ks+[body]:
 for c in o.animation_data.action.fcurves:
  for pt in c.keyframe_points:pt.interpolation='LINEAR'
s.frame_end=2055
s.name='P1105 | 步行与左右挥钳复核'
s['scope']='P1094 with relieved rear brackets. Walking 1047_1, interpolation to neutral, bilateral nominal waves. Not controller output.'
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'P1105_协作82步行与双侧挥钳复核.blend'),compress=True)
