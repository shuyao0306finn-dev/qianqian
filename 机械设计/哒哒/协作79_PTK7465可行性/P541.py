from pathlib import Path
import sys,json,numpy as np,traceback
sys.path.insert(0,'P540_local')
try:
 import pymeshfix as m
 for mode in ['536','537_0.0001']:
  src=json.loads(Path(f'P{mode}.json').read_text());out={}
  for n,d in src.items():
   t=m.PyTMesh();t.set_quiet(1)
   t.load_array(np.array(d['v'],float),np.array(d['f'],np.int32))
   ok=t.clean(6,3)
   out[n]=dict(v=t.return_points().tolist(),f=t.return_faces().tolist(),ok=ok)
   Path(f'P541_{mode}.json').write_text(json.dumps(out))
except:Path('P541err.txt').write_text(traceback.format_exc())
