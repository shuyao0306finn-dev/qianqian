import bpy
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
w=bpy.context.window;default=w.scene
sc=[]
for tag in ('P1016','P988'):
 with bpy.data.libraries.load(str(next(Path.cwd().glob(tag+'_*.blend')))) as (f,t):
  t.scenes=[name for name in f.scenes if name.startswith(tag)]
 assert len(t.scenes)==1
 s=t.scenes[0];sc.append(s);w.scene=s;s.frame_set(1);s.sync_mode='FRAME_DROP'
 s.render.filepath='//review_'
 s.view_settings.view_transform='Standard'
 s.display.shading.background_type='WORLD'
 if tag=='P988':s.camera.data.ortho_scale=193
 for o in s.objects:o.select_set(False)
w.scene=sc[0];bpy.data.scenes.remove(default)
for a in w.screen.areas:
 if a.type=='VIEW_3D':
  sp=a.spaces.active;sp.shading.type='SOLID';sp.shading.color_type='MATERIAL';sp.overlay.show_overlays=False
  sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=8
  sp.clip_end=2500;sp.lock_camera=False
 if a.type=='DOPESHEET_EDITOR':
  for r in a.regions:
   if r.type=='WINDOW':
    with bpy.context.temp_override(area=a,region=r):
     try:bpy.ops.time.view_all()
     except:pass
for o in sc[1].objects:
 if o.type=='MESH':
  m=bpy.data.materials.new("Service color");m.diffuse_color=o.color
  o.data.materials.clear();o.data.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'P1021_双臂加强_变速短步与翻板检修.blend'),compress=True)
