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
 for o in obs:
  t=geo(o);ds=[]
  for j in range(33):
   u=j*math.pi/16
   p=Vector(c+R@np.array([2*math.cos(u),2*math.sin(u),1.62])) if j else Vector(c+1.62*R[:,2])
   a=[]
   for _ in range(12):
    d=t.ray_cast(p,Vector(R[:,2]),90)[0]
    if d==None:break
    a.append(round(np.dot(np.array(d)-c,R[:,2]),3));p=d+.001*Vector(R[:,2])
   ds.append(a)
  if any(ds):print(i,o.name,ds[0],ds[1],ds[9],ds[17],ds[25])
for o in obs:
 if 'DFR_motor' in o.name or 'DFR_logic' in o.name or 'DFR0753' in o.name:
  t=geo(o)
  print(o.name,[(x,y,round(v.z,3)) for x in (0,4,6.5)for y in (24,25,40,40.9)if (v:=t.ray_cast(Vector((x,y,60)),Vector((0,0,-1)),35)[0])!=None])
