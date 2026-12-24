import bpy
s=bpy.context.scene
s.render.resolution_x=848;s.render.resolution_y=560
s.render.image_settings.file_format='FFMPEG';s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264'
s.render.ffmpeg.constant_rate_factor='HIGH';s.render.ffmpeg.ffmpeg_preset='REALTIME'
s.render.filepath=bpy.path.abspath('//P1019_变速短步实速.mp4')
s.render.fps=30;s.frame_end=278
for o in s.objects:
 if o.animation_data and o.animation_data.action:
  for c in o.animation_data.action.fcurves:
   for p in c.keyframe_points:p.co.x=(p.co.x-1)/2+1
   c.update()
s.view_settings.view_transform='Standard';s.render.film_transparent=False
s.display.shading.background_type='WORLD'
s.world.color=(.81,.84,.85)
bpy.ops.render.render(animation=True)
