from pathlib import Path
exec(Path('P893.py').read_text(encoding='utf-8-sig').split('auditdata={}')[0])
import numpy as np
def pts(o):return np.array([list(o.matrix_world@v.co)for v in o.data.vertices])
def axes(i):
 h=next(o for o in obs if 'HornPlan' in o.name and o.name.endswith(str(i)))
 shaft=D['P20_PTK_%d_SHAFT'%i]
 p=pts(h);c=pts(shaft).mean(0);a=p[:42];b=p[42:];n=b.mean(0)-a.mean(0);n/=np.linalg.norm(n)
 if np.dot(n,p.mean(0)-pts(D['P20_PTK_%d_BODY'%i]).mean(0))<0:n=-n
 u=p.mean(0)-c;u-=n*np.dot(n,u);u/=np.linalg.norm(u)
 return h,shaft,c,np.array([u,np.cross(n,u),n]).T
o=D["P300_Joined"];tr=geo(o);inv=o.matrix_world.copy()
legs=[D['P316_Rear_2'],D['P316_Rear_3']];r={a.name:[10]for a in legs};verts={a:[v.co.copy()for v in a.data.vertices]for a in legs}
for frame in range(1,314):
 s.frame_set(frame);m=inv@o.matrix_world.inverted()
 for a in legs:
  u=m@a.matrix_world;d=r[a.name][0]
  for v in verts[a]:
   q=u@v;dist=tr.find_nearest(q,d)[3]
   if dist!=None and dist<d:
    d=dist;r[a.name]=[d,frame,list(q)]
Path("P977.json").write_text(json.dumps(r))
