from pathlib import Path
import sys,json,numpy as np,traceback
sys.path.insert(0,'P535_local')
import manifold3d as m
try:
 src=json.loads(Path('P536.json').read_text());summary={}
 for tol in [.0001,.0005,.001,.002,.005,.01]:
  out={}
  for n,d in src.items():
   if n=='P340_Arc':continue
   v=np.array(d['v']);f=np.array(d['f'],np.uint64)
   v=np.round(v/tol)*tol
   a=m.Manifold(m.Mesh64(v,f));b=a.simplify(tol);r=b.to_mesh64()
   fv=np.array(r.tri_verts);v=np.array(r.vert_properties);f=v[fv]
   summary[n+str(tol)]=[str(b.status()),a.volume(),b.volume(),len(f),int((np.linalg.norm(np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0]),axis=1)<2e-10).sum())]
   out[n]=dict(v=v.tolist(),f=fv.tolist())
  Path(f'P597_{tol}.json').write_text(json.dumps(out))
 Path('P597.json').write_text(json.dumps(summary))
except:Path('P597err.txt').write_text(traceback.format_exc())
