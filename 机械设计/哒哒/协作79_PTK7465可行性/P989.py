import bpy,bmesh,math,json,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from itertools import combinations
s=bpy.context.scene;assert s.name.startswith('P988'),s.name
objs=[o for o in s.objects if o.type=='MESH']
def dyn(o):return o.name.startswith(('P275','E16','C71_DFR'))
def read(o):
 ob=o.evaluated_get(bpy.context.evaluated_depsgraph_get());b=bmesh.new();b.from_mesh(ob.data);b.transform(ob.matrix_world)
 t=BVHTree.FromBMesh(b);p=np.array([list(v.co)for v in b.verts]);b.free()
 return t,p.min(0),p.max(0),p
def rig(o):return o.name.split('_service')[0]
static={o:read(o) for o in objs if not dyn(o)}
records=[];hits={};anchor={};cnt=0;checks=0
for i in range(1,217):
 s.frame_set(i)
 d=static.copy()
 for o in objs:
  if dyn(o) and not o.hide_render:d[o]=read(o)
 for a,b in combinations(d,2):
  if not dyn(a) and not dyn(b):continue
  t,lo,hi,p=d[a];u,bl,bh,q=d[b];cnt+=1
  if np.any(np.minimum(hi,bh)-np.maximum(lo,bl)<-.00005):continue
  checks+=1
  if t.overlap(u):hits.setdefault(rig(a)+' / '+rig(b),[]).append(i)
 entry={'frame':i}
 for o in d:
  if o.name.startswith('P275'):
   v=d[o][-1].reshape(-1,32,3).mean(1);v0=anchor.setdefault(o.name,v[0])
   entry[rig(o)]=[float(np.linalg.norm(np.diff(v,axis=0),axis=1).sum()),float(np.linalg.norm(v[0]-v0))]
  if o.name.startswith('E16'):entry[rig(o)]=d[o][-1].mean(0).tolist()
 records.append(entry)
 if i in (1,76,110,187):
  s.render.filepath=bpy.path.abspath('//P989_'+str(i)+'.png');bpy.ops.render.render(write_still=True)
print('result',cnt,checks,[(k,len(v),v[:2]) for k,v in hits.items()])
for k in ('P275_P03','P275_G01'):
 a=np.array([e[k]for e in records]);print(k,a.min(0),a.max(0))
Path('P989.json').write_text(json.dumps(dict(frames=records,hits=hits,count=cnt,checks=checks)))
