from pathlib import Path
import bpy,json,numpy as np,math
from mathutils import Quaternion,Vector
s=bpy.context.scene;s.frame_set(1)
D=bpy.data.objects
hs=[D['P20_Hip_'+str(i)]for i in range(4)];ks=[D[('P20_Knee_'if i<2 else 'P59_Knee_')+str(i)]for i in range(4)]
X=np.array(json.loads(Path("P1045.json").read_text())["X"])
assert np.max(abs(X-np.array(json.loads(Path("P1038.json").read_text())["X"])))<1e-10
dt=np.load('P1045_v.npz')['dt'];sec=np.r_[0,np.cumsum(np.tile(dt,3))]
frames=1+sec*60
for j,o in enumerate(hs+ks+[D['P20_BodyPose']]):
 if j<8:
  q=o.rotation_quaternion.copy();quats=np.array([list(q@Quaternion((0,0,1),x[j+6]))for x in X])
 else:
  quats=np.array([list(Quaternion(v.normalized(),v.length)) if v.length else [1,0,0,0] for v in map(Vector,X[:,3:6])])
 for c in o.animation_data.action.fcurves:
  vals=(quats if c.data_path=='rotation_quaternion' else X)[:,c.array_index]
  assert len(c.keyframe_points)==len(X)
  c.keyframe_points.foreach_set("co",np.column_stack([frames,vals]).astype("float32").ravel())
  c.update()
old=np.array(json.loads(Path("P1016time.json").read_text())['frames'])
for m in s.timeline_markers:m.frame=round(frames[np.argmin(abs(old-m.frame))])
s.frame_end=math.ceil(frames[-1]);s.name="P1050 | 单侧移重与三轮短步"
s['scope']='P1045 nominal, 7.5 mm / 10.013 s. No actual servo commands or release.'
s.frame_set(1)
Path("P1050time.json").write_text(json.dumps(dict(seconds=sec.tolist(),frames=frames.tolist())))
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'P1050_单侧移重与双线检修_复核.blend'),compress=True)
