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
for i in range(4):
 h,sf,c,R=axes(i)
 print(i,dict(h.items()),c,R[:,2])
 for ob in [h,sf]:
  v=(pts(ob)-c)@R;print(v.min(0),v.max(0),v[:2],v[17:23])
for o in obs:
 if o.name.startswith('C71_DFR_motor'):print(sorted(set(tuple(row) for row in pts(o).round(2) if row[2]<52.9))[:24])
