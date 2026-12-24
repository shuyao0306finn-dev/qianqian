import importlib.util as u, numpy as np,json
from pathlib import Path
d=np.load('P1061geo.npz')
with open('P1063.txt','w')as f:
 print([(x,bool(u.find_spec(x))) for x in ('trimesh','skimage','numba','manifold3d','rtree','scipy','vtk','igl')],file=f)
 for i,n in enumerate(['P289_0','P340_Arc','P289_5','P289_6']):
  a=json.loads(Path('P1061.json').read_text(encoding='utf8'))['axes'][i]
  p=d[n+'_p']-a['hip_mm'];r=np.linalg.norm(p[:,:2],axis=1)
  print(n,r.min(),file=f)
  for z in np.unique(p[r<8,2].round(1))[-14:]:
   s=r[(p[:,2].round(1)==z)&(r<8)]
   print(z,round(s.min(),2),round(s.max(),2),s.size,file=f)
 print(json.loads(Path('P348.json').read_text())[0]['wave'][15],file=f)
