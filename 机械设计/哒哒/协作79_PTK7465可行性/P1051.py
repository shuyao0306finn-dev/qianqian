import bpy
from pathlib import Path
exec(Path('P1017.py').read_text(encoding='utf-8-sig').replace("P1017","P1051").replace("P1016","P1050").replace("X=d['X']","X=json.loads(Path('P1045.json').read_text())['X']"),{})
bpy.context.window.scene=next(o for o in bpy.data.scenes if o.name.startswith('P988'))
exec(Path('P989.py').read_text(encoding='utf-8-sig').split(" if i in (1,76")[0]+"\nPath('P1052.json').write_text(json.dumps(dict(frames=records,hits=hits,count=cnt,checks=checks)))",{})
assert Path("P1052.json").read_text()==Path("P1023.json").read_text()
bpy.context.window.scene=next(o for o in bpy.data.scenes if o.name.startswith('P1050'))
exec(Path('P1019.py').read_text(encoding='utf-8-sig').replace('P1019_变速短步实速','P1053_单侧移重实速').replace('frame_end=278','frame_end=302'),{})
