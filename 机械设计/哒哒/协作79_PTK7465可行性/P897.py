from pathlib import Path
exec(Path('P893.py').read_text(encoding='utf-8-sig').split('auditdata={}')[0])
import numpy as np
info={}
for o in obs:
 p=np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices])
 info[o.name]=dict(lo=p.min(0).round(4).tolist(),hi=p.max(0).round(4).tolist(),center=((p.max(0)+p.min(0))/2).round(4).tolist(),verts=len(p))
Path('P897.json').write_text(json.dumps(info))
