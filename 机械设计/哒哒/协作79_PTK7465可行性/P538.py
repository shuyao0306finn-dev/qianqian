import json,numpy as np
from pathlib import Path
d=json.loads(Path('P537_0.0001.json').read_text());out={}
for n,r in d.items():
 v=np.array(r['v']);f=np.array(r['f']);a=v[f]
 i=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1).argmin()
 out[n]=[a[i].round(7).tolist(),len(set(map(tuple,v.tolist())))-len(v),len(r['ids'])]
Path('P538.json').write_text(json.dumps(out))
