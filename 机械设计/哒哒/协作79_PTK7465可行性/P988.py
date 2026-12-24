from pathlib import Path
exec(Path("P986.py").read_text(encoding="utf-8-sig").split("r={};peak=")[0].replace('P986','P988'))

import bpy
scene=bpy.data.scenes.new("P988 | 断电拆装路径")
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=.001
scene.render.fps=24;scene.frame_start=1;scene.frame_end=216
scene.render.engine='BLENDER_WORKBENCH';scene.display.shading.color_type='OBJECT';scene.display.shading.show_cavity=True
scene.render.resolution_x=960;scene.render.resolution_y=720;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
world=bpy.data.worlds.new("Neutral");world.color=(.84,.87,.90);scene.world=world
cam=bpy.data.objects.new("Camera_P988",bpy.data.cameras.new("Camera_P988"))
scene.collection.objects.link(cam);scene.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=159
cam.location=(164,99,197);cam.rotation_euler=(Vector((0,4,59))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.clip_end=800
colors={'P300':(.10,.13,.17),'E02':(.29,.34,.39),'E15':(.78,.39,.07),'E16_DFR0753_motor':(.025,.37,.33),'E16_DFR0753_logic':(.06,.32,.80),'C71_DFR':(.91,.42,.04),'P275_P':(.84,.035,.023),'P275_G':(.012,.018,.028)}
items={}
for o in pick("P300","E02","E15","E16","C71_DFR","P275","C71_Battery","P279","E12","E13","C71_T","E07","E14","C71_Speaker","F71_Battery"):
 if o in lines:
  mesh=bpy.data.meshes.new(o.name);mesh.from_pydata(flex(0)[0][o].tolist(),[],polys[o]);mesh.update()
  b=bmesh.new();b.from_mesh(mesh);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(mesh);b.free()
  for p in mesh.polygons:p.use_smooth=True
 else:
  mesh=o.data.copy();mesh.transform(o.matrix_world)
 mesh.materials.clear()
 u=bpy.data.objects.new(o.name+'_service',mesh);scene.collection.objects.link(u);items[o]=u
 u.color=(*next((v for k,v in colors.items()if o.name.startswith(k)),(.23,.25,.29)),1)
def smooth(t):return t*t*(3-2*t)
def addpos(u,frames):
 for (lo,p),(hi,q)in zip(frames,frames[1:]):
  for i in range(lo,hi+1):
   u.location=Vector(p).lerp(Vector(q),smooth((i-lo)/(hi-lo)));u.keyframe_insert('location',frame=i)
for o,st in [(pick("C71_DFR_motor")[0],8),(pick("C71_DFR_logic")[0],115)]:
 u=items[o];addpos(u,[(st,(0,0,0)),(st+24,(0,0,113))])
 for k in [st+24,st+25]:
  u.hide_render=u.hide_viewport=k==st+25
  for name in ('hide_render','hide_viewport'):u.keyframe_insert(name,frame=k)
addpos(items[block],[(147,(0,0,0)),(161,(0,0,10)),(171,(0,2,10)),(210,(0,2,100))])
for o in lines:
 u=items[o];u.shape_key_add(name='Basis');u.data.shape_keys.use_relative=False
 u.data.shape_keys.key_blocks[0].interpolation='KEY_LINEAR'
for k in range(75):
 a=70*smooth(k/74)
 vs,q,amp=flex(a)
 u=items[mot];u.rotation_mode='QUATERNION';u.matrix_world=q
 for n in ('location','rotation_quaternion'):u.keyframe_insert(n,frame=35+k)
 for o in lines:
  u=items[o]
  if k:
   key=u.shape_key_add(name='angle_%.3f'%a,from_mix=False)
   key.data.foreach_set('co',np.array(vs[o],dtype=np.float32).ravel());key.interpolation='KEY_LINEAR'
  keys=u.data.shape_keys;keys.eval_time=keys.key_blocks[-1].frame;keys.keyframe_insert('eval_time',frame=k+35)
for u in items.values():
 for v in [u,u.data.shape_keys]:
  if v and v.animation_data and v.animation_data.action:
   for curve in v.animation_data.action.fcurves:
    for pt in curve.keyframe_points:pt.interpolation='LINEAR'
for i,name in [(1,'已卸上层与动力压片螺钉'),(8,'取压片'),(35,'翻起动力板'),(109,'保持70度及卸逻辑板螺钉'),(115,'取下层压片'),(147,'提升10'),(161,'侧移2'),(171,'竖直取出')]:scene.timeline_markers.new(name,frame=i)
scene['范围']='只核两条输入线的几何可达性。上层及螺钉省略，实际焊点、其他支路与手持空间未核。禁止照动画带电操作。'
scene.frame_set(1)
bpy.data.libraries.write(str(Path.cwd()/'P988_双主线定长翻板拆装.blend'),{scene},compress=True,fake_user=True)
