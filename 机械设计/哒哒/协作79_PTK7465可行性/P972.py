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
a=D['P316_Rear_3'];b=D['P300_Joined']
for frame in [190,207,215,245,254]:
 s.frame_set(frame);print(frame,len(geo(a).overlap(geo(b))))
s.frame_set(1)
exec(Path("P963.py").read_text(encoding="utf-8-sig").replace("P963","P972"),{})
exec(Path("P950.py").read_text(encoding="utf-8-sig").replace("P950","P973"),{})
