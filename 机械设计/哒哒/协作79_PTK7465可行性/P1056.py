from pathlib import Path
import bpy,json
d={}
for tag,k in [('P1053',127),('P1026',99)]:
 s=bpy.data.scenes.new(tag)
 bpy.context.window.scene=s
 seq=s.sequence_editor_create().sequences.new_movie("review",str(next(Path.cwd().glob(tag+'*.mp4'))),1,1)
 s.render.fps=round(seq.fps)
 s.render.resolution_x=seq.elements[0].orig_width;s.render.resolution_y=seq.elements[0].orig_height;s.render.resolution_percentage=65
 s.render.image_settings.file_format='PNG'
 s.view_settings.view_transform='Standard'
 s.frame_set(k);s.render.filepath=bpy.path.abspath('//P1056_'+tag+'.png')
 bpy.ops.render.render(write_still=True)
 d[tag]=[seq.frame_duration,seq.fps,s.render.resolution_x,s.render.resolution_y]
Path("P1056.json").write_text(json.dumps(d))
