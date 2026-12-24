import bpy,json,math
from pathlib import Path
from mathutils import Quaternion,Vector
s=bpy.context.scene
out={}
for frame in [1,33,38,54,75,215,220,236,257,541,706,828]:
 s.frame_set(frame)
 s.render.filepath=bpy.path.abspath('//P574_frames/'+str(frame)+'.png')
 bpy.ops.render.render(write_still=True)
 out[frame]=list(bpy.data.objects["P20_BodyPose"].location)
Path('P574.json').write_text(json.dumps(out))
