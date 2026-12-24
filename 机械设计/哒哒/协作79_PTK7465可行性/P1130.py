from pathlib import Path
exec(Path("P1113.py").read_text(encoding='utf-8-sig').split('X=np.load')[0])
d=np.load('P1124_1047_1.npz');X=d['X'];frames=1+60*np.r_[0,np.cumsum(d['dt'])]
Path('P1130time.json').write_text(json.dumps(dict(frames=frames.tolist())))
for o in hs+ks+[body]:o.animation_data_clear()
s.timeline_markers.clear()
def key(x,f):
 for j,o in enumerate(hs+ks):
  o.rotation_quaternion=qs[j]@Quaternion((0,0,1),x[j+6]);o.keyframe_insert('rotation_quaternion',frame=f)
 v=Vector(x[3:6]);body.rotation_quaternion=Quaternion(v.normalized(),v.length) if v.length else Quaternion();body.location=x[:3];body.keyframe_insert('rotation_quaternion',frame=f);body.keyframe_insert('location',frame=f)
for f,x in zip(frames,X):key(x,f)
for k in (135,175,281,759):s.timeline_markers.new("步态采样 "+str(k),frame=round(frames[k]))
for i,a in enumerate(rd("P348")):
 tilt=np.array([np.zeros(14).tolist()]+a['tilt']);wave=np.array([o['pose']for o in a['wave']])
 path=np.vstack([tilt,np.tile(wave[1:],(3,1)),tilt[-2::-1]])
 start=807+i*720;s.timeline_markers.new("挥钳 "+str(i),frame=start)
 for k,x in enumerate(path):
  x[:2]+=X[-1,:2];key(x,start+3*k)
for o in hs+ks+[body]:
 for c in o.animation_data.action.fcurves:
  for p in c.keyframe_points:p.interpolation='LINEAR'
s.frame_end=2187;s.name='P1130 | 分段移重与双侧挥钳'
s['scope']='P1124 1047_1 retimed, then neutral interpolation, then 2 x 3 nominal waves. No servo commands.'
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'P1130_分段移重与双侧挥钳.blend'),compress=True)
