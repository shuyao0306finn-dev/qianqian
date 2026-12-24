import bpy
from pathlib import Path
print("scenes",list(bpy.data.scenes.keys()),bpy.context.scene.name)
exec(Path('P1017.py').read_text(encoding='utf-8-sig').replace('P1017','P1022'),{})
bpy.context.window.scene=next(o for o in bpy.data.scenes if o.name.startswith('P988'))
exec(Path('P989.py').read_text(encoding='utf-8-sig').replace("P989","P1023"),{})
