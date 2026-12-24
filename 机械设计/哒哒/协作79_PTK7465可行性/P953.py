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
from mathutils import Matrix
base={o:geo(o)for o in obs};bb={o:box(o)for o in obs}
out={}
for i in [2,3]:
 h,sf,c,R=axes(i)
 hip=sf.parent;origin=hip.matrix_world.translation;parts=[o for o in obs if o.parent in [hip,h.parent]]
 print(i,hip.name,list(origin),[o.name for o in parts])
 rays=[(Vector(c+R@np.array([rad*math.cos(w),rad*math.sin(w),1.63])),Vector(R[:,2]))for rad in (0,1,2)for w in np.arange(0,2*math.pi,math.pi/16)]
 mats={}
 for o in parts:
  b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world);mats[o]=b
 for sign in [1]:
  run=[]
  for k in range(0,76):
   m=Matrix.Translation((0,0,k*.25))
   hit=[];tool=[]
   for o in parts:
    b=mats[o].copy();b.transform(m);t=BVHTree.FromBMesh(b);b.free()
    for a in obs:
     if a in parts or a.name.startswith(('S71','E08','E09','E17','E18','P278','F71','C71','E0','P275','E1','P279')):continue
     if t.overlap(base[a]):hit.append([o.name,a.name])
   for a in obs:
    if a in parts or a.name.startswith(('S71','E08','E09','E17','E18','P278','F71','C71','E0','P275','E1','P279')):continue
    for p,d in rays:
     if base[a].ray_cast(m@p,m.to_3x3()@d,75)[0]!=None:tool.append(a.name);break
   run.append([k*.25,hit,tool])
   if hit or (not tool and k>0):break
  out[str((i,sign))]=run;print(run[-1])
 for b in mats.values():b.free()
Path('P953.json').write_text(json.dumps(out))
