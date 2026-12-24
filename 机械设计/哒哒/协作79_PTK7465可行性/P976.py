from pathlib import Path
exec(Path('P755.py').read_text(encoding='utf-8-sig').split('for i in (0,1):')[0])
s.display.shading.color_type="MATERIAL";s.render.resolution_x=1024;s.render.resolution_y=640
for o in s.objects:
 if o.type in ('MESH','CURVE','FONT'):o.hide_render=not o.visible_get() or o.name.startswith('Studio')
for j,(p,d,size) in enumerate([((0,0,43),(1,-.46,.12),274),((65,42,41),(1,0,0),78),((92,-52,28),(.637,-.604,-.479),94)]):
 target=Vector(p);cam.data.ortho_scale=size;cam.location=target+Vector(d)*230;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=bpy.path.abspath(f'//P976_{j}.png');bpy.ops.render.render(write_still=True)
