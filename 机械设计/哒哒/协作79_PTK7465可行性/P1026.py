import bpy
bpy.context.window.scene=next(o for o in bpy.data.scenes if o.name.startswith("P988"))
s=bpy.context.scene
s.render.image_settings.file_format='FFMPEG';s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264'
s.render.ffmpeg.constant_rate_factor='HIGH';s.render.ffmpeg.ffmpeg_preset='REALTIME'
s.render.filepath=bpy.path.abspath('//P1026_双线翻板检修模拟.mp4')
bpy.ops.render.render(animation=True)
