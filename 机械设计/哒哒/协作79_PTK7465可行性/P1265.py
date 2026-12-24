import bpy,numpy as np,json,itertools
from mathutils import Vector
from mathutils.bvhtree import BVHTree as BV
from pathlib import Path
B=bpy.data.objects['P20_BodyPose'].matrix_world.inverted()
g=bpy.context.evaluated_depsgraph_get()
objs=[]
def box(c,d):
 v=[Vector(c)+Vector(np.array(s)*d/2) for s in itertools.product([-1,1],repeat=3)]
 return BV.FromPolygons(v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]),np.array(v)
for o in bpy.context.scene.objects:
 if o.type not in ('MESH','CURVE') or o.hide_render:continue
 ob=o.evaluated_get(g);m=ob.to_mesh();M=B@ob.matrix_world
 v=[M@p.co for p in m.vertices]
 if v and max(t.z for t in v)>65 and min(t.z for t in v)<90:
  objs.append((o.name,BV.FromPolygons(v,[list(p.vertices) for p in m.polygons]),np.min(v,0),np.max(v,0)))
 ob.to_mesh_clear()
zones=np.array(json.loads(Path('P1144zones.json').read_text()))[1:]
def check(c,d):
 b,v=box(c,d);a=v.min(0);h=v.max(0)
 hits=['wire'+str(i+1) for i in np.where((abs(zones[:,:3]-c)<(zones[:,3:]+d)/2).all(1))[0]]
 for name,t,l,u in objs:
  if (a>=u).any() or (h<=l).any():continue
  if b.overlap(t) or ((l>=a)&(u<=h)).all():hits.append(name)
 return hits
out=[]
for size in [[51,16.6,8.5],[16.6,51,8.5],[51,17,8.5],[17,51,8.5]]:
 d=np.array(size)
 free=[]
 for c in itertools.product(np.arange(-25.5,16,2),range(-7,34,2),range(72,84)):
  hits=check(c,d+2)
  if all(h.startswith(("wire","A82_卷线")) for h in hits):free.append([list(map(float,c)),hits])
 out.append([size,check([-5.5,13,75],d),len(free),sum(not t[1] for t in free),sorted(free,key=lambda v:len(v[1]))[:1]])
Path('P1265.json').write_text(json.dumps(out,ensure_ascii=False),encoding='utf8')


