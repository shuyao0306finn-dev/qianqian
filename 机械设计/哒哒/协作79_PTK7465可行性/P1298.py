from pathlib import Path
exec(Path('P1293.py').read_text(encoding='utf-8-sig').split('for t in zones:')[0])
import math
for j,arr in enumerate(json.loads(Path('P1297.json').read_text())):
 x=np.array(arr);dist={}
 for i,t in enumerate(zones):
  dist['zone'+str(i+1)]=np.linalg.norm(np.maximum(0,abs(x-t[:3])-np.array(t[3:])/2),axis=1)
 for name,b,l,u in objs:
  if name.startswith(('P1275_出线','E15','P1275_UBEC')):continue
  h=np.linalg.norm(np.maximum(0,np.maximum(l-x,x-u)),axis=1)
  if h.min()>6:continue
  dist[name]=h if name.startswith(('E','P1275')) else np.array([b.find_nearest(Vector(v))[3] for v in x])
 print(j,sorted([(round(float(z.min()),3),k,x[z.argmin()].round(2)) for k,z in dist.items()],key=lambda q:q[0])[:4])
 v=np.diff(x,axis=0);r=np.linalg.norm(v[1:],axis=1)*np.linalg.norm(v[:-1],axis=1)*np.linalg.norm(v[1:]+v[:-1],axis=1)/(2*np.linalg.norm(np.cross(v[1:],v[:-1]),axis=1))
 print('radius',r.min(),x[r.argmin()+1],np.linalg.norm(v,axis=1).max())
for name,b,l,u in objs:
 if name.startswith('E15'):print(l,u,[b.ray_cast(Vector((x,-31,54)),Vector((0,0,-1)))[0] for x in [-5,4]])

