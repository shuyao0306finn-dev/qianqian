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
for i in [2]:
 h,sf,c,R=axes(i);n=Vector(R[:,2]);t=geo(D['P300_Joined'])
 for rad in [1.95,2.1,2.25,2.4,2.6,2.8,3,3.25,3.6]:
  ds=[]
  for j in range(256):
   w=j*math.pi/128;p=Vector(c+R@np.array([rad*math.cos(w),rad*math.sin(w),1.63]));d=[]
   for _ in range(6):
    q=t.ray_cast(p,n,75)[0]
    if q==None:break
    p=q+n*.002;d.append(round((q-Vector(c)).dot(n),3))
   ds.append(d)
  print(rad,set(len(d)for d in ds),min(ds),max(ds),sum(len(d)>2 for d in ds))
