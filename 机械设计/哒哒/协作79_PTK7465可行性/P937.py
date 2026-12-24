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
r={}
for i in range(4):
 h,sf,c,R=axes(i)
 for o in [D[['P289_2','P170_FrontLower_1','P316_Rear_2','P316_Rear_3'][i]]]+([D['P297_DoubleSpacer']] if i==0 else []):
  t=geo(o)
  for x in [0,10,13]:
   key=o.name+'_'+str(x);a=[]
   for z in np.arange(1.65,12,.1):
    p=Vector(c+R@np.array([x,0,z]));ds=[]
    for j in range(32):
     w=j*math.pi/16
     d=t.ray_cast(p,Vector(R@np.array([math.cos(w),math.sin(w),0])),5)[3]
     if d!=None:ds.append(d)
    if len(ds)==32:a.append([round(z,2),round(min(ds),3),round(max(ds),3)])
   r[key]=a
   print(key,len(a),a[:1],a[-1:],min([t[1]for t in a],default=None),t.ray_cast(Vector(c+R@np.array([x,0,1.62])),Vector(R[:,2]),40)[3])
Path('P937.json').write_text(json.dumps(r))
