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
for name in ['C71_DFR_motor_RearKeeper','E16_DFR0753_motor','C71_DFR_logic_RearKeeper','E16_DFR0753_logic']:
 o=D[name];t=geo(o)
 for y in ([23.9,24.2,24.6,25,25.2,25.5,26]if 'motor'in name else [39,39.5,39.8,40.2,40.6,40.9]):
  p=Vector((5,y,60));a=[]
  for j in range(12):
   q=t.ray_cast(p,Vector((0,0,-1)),35)[0]
   if q==None:break
   a.append(round(q.z,3));p=q-Vector((0,0,.001))
  print(name,y,a)
for o in obs:
 if 'Hip_F' in o.name:
  t=geo(D['S71_UpperShell_InternalSeat_CandidateA'])
  for v in pts(o):
   q,n,_,d=t.find_nearest(Vector(v))
   if d<.55:print('wall',v,d,t.ray_cast(q-n*.002,-n,10)[3])
