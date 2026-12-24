from pathlib import Path
import bpy,json,numpy as np,math
from mathutils import Vector
s=bpy.context.scene;s.frame_set(1)
dt=np.load('P1013_v.npz')['dt'];sec=np.r_[0,np.cumsum(np.tile(dt,3))]
scene=bpy.data.scenes.new('P1016 | 三轮变速短步')
scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=.001
scene.render.fps=60;scene.render.fps_base=1.;scene.frame_start=1;scene.frame_end=1+math.ceil(sec[-1]*60)
frames=1+sec*60
scene.render.engine='BLENDER_WORKBENCH';scene.display.shading.color_type='MATERIAL';scene.display.shading.show_cavity=True
scene.render.resolution_x=1060;scene.render.resolution_y=700;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
world=bpy.data.worlds.new("Neutral");world.color=(.92,.94,.96);scene.world=world
cam=bpy.data.objects.new("P1016 Camera",bpy.data.cameras.new("P1016 Camera"))
scene.collection.objects.link(cam);scene.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=272
cam.location=(195,-245,122);cam.rotation_euler=(Vector((0,-11,43))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.clip_end=950
count=0
for o in list(s.objects):
 if not o.visible_get() or o.type in ('CAMERA','LIGHT'):continue
 if o.type=='EMPTY' and not(o.animation_data or o.children):continue
 scene.collection.objects.link(o)
 if o.type in ('MESH','CURVE','FONT'):o.hide_render=False
 if o.animation_data and o.animation_data.action:
  count+=1
  for c in o.animation_data.action.fcurves:
   assert len(c.keyframe_points)==937
   for k,p in enumerate(c.keyframe_points):
    p.co.x=frames[k];p.interpolation='LINEAR'
   c.update()
assert count==9
for m in s.timeline_markers:
 scene.timeline_markers.new(m.name,frame=round(frames[m.frame-1]))
scene.frame_set(1)
scene['scope']='P994 nominal geometry; retimed design axis poses only. 3 x 2.5 mm target. No actual servo signals.'
Path("P1016time.json").write_text(json.dumps(dict(seconds=sec.tolist(),frames=frames.tolist())))
bpy.data.libraries.write(str(Path.cwd()/'P1016_双臂加强与三轮变速短步.blend'),{scene},compress=True,fake_user=True)
