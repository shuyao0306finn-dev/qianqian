from pathlib import Path
import bpy,json,numpy as np
s=bpy.context.scene;s.render.resolution_x=848;s.render.resolution_y=560;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.world.color=(.84,.87,.89);s.render.film_transparent=False
for k in (180,801,1521):
 s.frame_set(k);s.render.filepath=bpy.path.abspath('//P1107_'+str(k)+'.png');bpy.ops.render.render(write_still=True)
exec(Path("P1019.py").read_text(encoding="utf-8-sig").replace("P1019_变速短步实速","P1107_步行与左右挥钳实速").replace("frame_end=278","frame_end=1028"))
