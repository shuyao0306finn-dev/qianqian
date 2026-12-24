import bpy,math,json
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene;s.frame_set(1);s.render.engine='BLENDER_WORKBENCH'
s.display.shading.light='STUDIO';s.display.shading.color_type='OBJECT';s.display.shading.show_cavity=True
s.render.resolution_x=820;s.render.resolution_y=700;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.film_transparent=False
cam=s.camera;cam.animation_data_clear()
for c in list(cam.constraints):cam.constraints.remove(c)
cam.parent=None;cam.data.type='ORTHO';cam.data.ortho_scale=98
for i in (0,1):
 arm=['P289_0','P340_Arc'][i];sign=1-2*i
 for o in s.objects:
  if o.type in ('MESH','CURVE','FONT'):
   o.hide_render=not(o.name==arm or o.name.startswith(f'P20_PTK_{i}_'))
   o.color=(.06,.37,.46,1)if o.name==arm else (.22,.23,.27,1)
 for j,d in enumerate([(0,-1,.08),(sign,-.2,.18),(-sign,-.15,.15),(.1*sign,.1,1)]):
  target=Vector([80*sign,-36,42]);cam.location=target+Vector(d)*190;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
  s.render.filepath=bpy.path.abspath(f'//P755_{i}_{j}.png');bpy.ops.render.render(write_still=True)
