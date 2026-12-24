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
ts={o:geo(o) for o in obs}
out={}
for i in range(4):
 h,sf,c,R=axes(i);n=Vector(R[:,2]);hit=[]
 b=bmesh.new();bmesh.ops.create_cone(b,cap_ends=True,segments=96,radius1=2.002,radius2=2.002,depth=75,matrix=Matrix.Translation(Vector(c)+n*(37.5+1.63))@n.to_track_quat('Z','Y').to_matrix().to_4x4())
 t=BVHTree.FromBMesh(b)
 for o in obs:
  if t.overlap(ts[o]):hit.append(o.name)
 b.free();out['tool'+str(i)]=hit
for name,y in [('logic',40.27),('motor',24.53)]:
 o=D['C71_DFR_'+name+'_RearKeeper'];a=D['E16_DFR0753_'+name]
 for x in [-5,5]:
  vals=[]
  for u in np.linspace(x-1.385,x+1.385,15):
   for v in np.linspace(y-.62,y+.62,9):
    p=ts[a].ray_cast(Vector((u,v,58)),Vector((0,0,-1)),30)[0]
    vals.append(ts[o].ray_cast(p,Vector((0,0,1)),10)[3])
  out[name+str(x)]=[min(vals),max(vals)]
Path('P963.json').write_text(json.dumps(out))
