import bpy,json
from pathlib import Path
D={o.name:[o.type,o.visible_get(),o.parent.name if o.parent else '',[round(v,2)for v in o.dimensions]]for o in bpy.context.scene.objects}
Path('P511.json').write_text(json.dumps(D))
