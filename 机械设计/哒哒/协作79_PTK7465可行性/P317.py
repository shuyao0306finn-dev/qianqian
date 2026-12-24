from pathlib import Path
import json,numpy as np
from scipy.spatial import ConvexHull
d=Path(__file__).parent
g=json.loads(next(d.glob('P301*.json')).read_text(encoding='utf8'))
for j,v in enumerate(json.loads(next(d.glob('P316*.json')).read_text(encoding='utf8'))):
 p=np.array(v.pop('low'));f=g['feet'][2+j];f['sole_vertices_mm']=v.pop('sole');f['full_convex_hull_vertices_mm']=p[ConvexHull(p).vertices].tolist()
 next(t for t in g['parts']if t['name']=='P289_'+str(j+3)).update(v)
g['scope']='P316 integral rear toe revisions only. Rest P300.'
(d/'P317_同版质量轴线足面输入.json').write_text(json.dumps(g),encoding='utf8')
for k in [302,303,304,311,312,313]:
 f=next(d.glob(f'P{k}*.py'));t=f.read_text(encoding='utf-8-sig').replace('P300 current','P316 current').replace('P308 neutral','P316 neutral')
 for j in [301,302,303,304,311,312,313]:t=t.replace(f'P{j}',f'P{j+16}')
 fn=d/f.name.replace(f'P{k}',f'P{k+16}')
 fn.write_text(t,encoding='utf8')
 if k!=303:exec(compile(t,str(fn),'exec'),{'__file__':str(fn)})
