from pathlib import Path
exec(Path('P755.py').read_text(encoding='utf-8-sig').split('for i in (0,1):')[0])
s.render.resolution_x=900;s.render.resolution_y=640
for i in (0,1):
 arm=['P289_0','P340_Arc'][i];sign=1-2*i
 for o in s.objects:
  if o.type in ('MESH','CURVE','FONT'):
   o.hide_render=not(o.name==arm or o.name.startswith(f'P20_PTK_{i}_'))
   o.color=(.045,.38,.40,1)if o.name==arm else (.12,.14,.16,1)
 target=Vector((sign*76,-36,44));cam.location=target+Vector((sign,-.52,-.18))*185;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.ortho_scale=92
 s.render.filepath=bpy.path.abspath(f'//P997_{i}.png');bpy.ops.render.render(write_still=True)
exec(Path('P976.py').read_text(encoding='utf-8-sig').replace('P976_', 'P997body_').replace(' target=Vector(p);',' if j:continue\n target=Vector(p);'))
