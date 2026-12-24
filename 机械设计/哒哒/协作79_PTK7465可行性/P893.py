from pathlib import Path
exec(Path('P530.py').read_text(encoding='utf-8-sig').split('out={}')[0])
from mathutils import Vector
from itertools import combinations
from collections import Counter
D=bpy.data.objects;dg=bpy.context.evaluated_depsgraph_get()
obs=[o for o in s.objects if o.visible_get() and o.type in ('MESH','CURVE') and not o.name.startswith(('Studio','Visual'))]
def group(o):return o.parent.name if o.parent else 'fixed'
def geo(o,audit=False):
 b=bmesh.new();b.from_mesh(o.evaluated_get(dg).data);b.transform(o.matrix_world)
 if audit:
  v=measure(b);left=set(b.verts);parts=[]
  while left:
   todo=[left.pop()];part=[]
   while todo:
    u=todo.pop();part.append(u)
    for e in u.link_edges:
     w=e.other_vert(u)
     if w in left:left.remove(w);todo.append(w)
   parts.append(len(part))
  v.update(parts=parts,group=group(o),mods=[m.name for m in o.modifiers],visible=o.visible_get(),render=not o.hide_render,dimensions=list(o.dimensions))
  auditdata[o.name]=v
 t=BVHTree.FromBMesh(b);b.free();return t
def box(o):return [(min(a),max(a)) for a in zip(*[o.matrix_world@Vector(v)for v in o.bound_box])]
def close(a,b):return all(min(v[1],w[1])>=max(v[0],w[0])for v,w in zip(bb[a],bb[b]))
auditdata={};bb={o:box(o) for o in obs};trees={o:geo(o,True)for o in obs}
pairs=[];hits={};count=0
for a,b in combinations(obs,2):
 key=a.name+' / '+b.name
 if close(a,b):
  n=len(trees[a].overlap(trees[b]));count+=1
  if n:hits[key]=n
 if group(a)!=group(b) and any('Hip_'in group(o) or 'Knee_'in group(o)for o in (a,b)):pairs.append((a,b,key))
Path('P893.json').write_text(json.dumps(dict(parts=auditdata,hits=hits,tests=count,pairs=len(obs)*(len(obs)-1)//2,dynamic=len(pairs),hidden=[o.name for o in s.objects if not o.visible_get() and o.type in ('MESH','CURVE')],others=[o.name for o in s.objects if o.visible_get()and o not in obs])))
s.frame_set(1)
moving=[o for o in obs if 'Hip_'in group(o) or 'Knee_'in group(o)]
for o in moving:del trees[o]
seq={};dups=0;events={};checks=0
for k in range(1,938):
 s.frame_set(k)
 key=tuple(tuple(o.parent.rotation_quaternion)for o in moving)
 if key in seq:dups+=1;continue
 seq[key]=k
 if k>313:continue
 cache=trees.copy()
 for o in moving:bb[o]=box(o)
 for a,b,name in pairs:
  if not close(a,b):continue
  for o in (a,b):
   if o not in cache:cache[o]=geo(o)
  checks+=1;n=len(cache[a].overlap(cache[b]))
  if n:events.setdefault(name,[]).append([k,n])
 if k%10==0:Path('P894.json').write_text(json.dumps(dict(frame=k,checks=checks,hits=events)))
Path('P894.json').write_text(json.dumps(dict(done=True,unique=len(seq),repeats=dups,extra=sum(k>313 for k in seq.values()),checks=checks,hits=events)))
