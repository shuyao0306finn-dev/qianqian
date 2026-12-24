from pathlib import Path
exec(Path('P1130.py').read_text(encoding='utf-8-sig').split('for k in (135')[0].replace('P1124_1047_1','P1237_380').replace('P1130time','P1238time'))
for o in hs+ks+[body]:
 for c in o.animation_data.action.fcurves:
  for p in c.keyframe_points:p.interpolation='LINEAR'
  c.update()
for k,n in [(380,'普通取消请求'),(450,'开始减速'),(454,'四足落地保持')]:s.timeline_markers.new(n,frame=round(frames[k]))
s.frame_end=int(np.ceil(frames[-1]));s.name='P1238 | 5V布局普通取消'
s['scope']='1047_4. XY and yaw from contact fit. Offline only. Normal cancel 380, ramp 450, hold 454.'
s.frame_set(1)
print(frames[[380,450,454,-1]])
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'P1238_双5V布局落足停步自验.blend'),compress=True)
