import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;D=bpy.data.objects;s.frame_set(1)
d=json.loads(Path('P441path.json').read_text());X=d['X']
hs=[D['P20_Hip_'+str(i)]for i in range(4)];ks=[D[('P20_Knee_'if i<2 else 'P59_Knee_')+str(i)]for i in range(4)]
body=D['P20_BodyPose'];qs=[o.rotation_quaternion.copy()for o in hs+ks]
assert all((a.matrix_world.translation-Vector(p)).length<.001 for a,p in zip(hs+ks,d['hp']+d['kp']))

patch=json.loads(Path('P458changes.json').read_text())
X=[patch['X'][i] for i in patch['changed']]
obs=[o for o in s.objects if o.type=='MESH' and o.visible_get() and not o.name.startswith(('Studio','Visual','WIRE','REROUTE'))]
mov=[o for o in obs if o.parent in hs+ks];fixed=[o for o in obs if o not in mov]
assert len(mov)==21 and len(fixed)==65,(len(mov),len(fixed))
def tree(o):
 b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world);t=BVHTree.FromBMesh(b);b.free();return t
def box(o):
 z=[o.matrix_world@Vector(v)for v in o.bound_box];return [(min(t),max(t))for t in zip(*z)]
cache={o:tree(o) for o in fixed};bb={o:box(o)for o in fixed}
for o in hs+ks+[body]:o.animation_data_clear()
hits={};count=0;seen=set()
for f,x in enumerate(X):
 key=tuple(x[6:])
 if key in seen:continue
 seen.add(key)
 for j,o in enumerate(hs+ks):o.rotation_quaternion=qs[j]@Quaternion((0,0,1),x[j+6])
 bpy.context.view_layer.update();trees=cache.copy()
 for i,a in enumerate(mov):
  bb[a]=box(a)
  for b in fixed+mov[:i]:
   if a.parent==b.parent or ('SHAFT' in a.name and 'HornPlan' in b.name)or('SHAFT' in b.name and 'HornPlan'in a.name):continue
   if any(min(u[1],v[1])<max(u[0],v[0])for u,v in zip(bb[a],bb[b])):continue
   for o in (a,b):
    if o not in trees:trees[o]=tree(o)
   count+=1;n=len(trees[a].overlap(trees[b]))
   if n:hits.setdefault(a.name+'/'+b.name,[]).append((f,n))
 if f%10==0 or f>=990:Path('P459.json').write_text(json.dumps(dict(frame=f,unique=len(seen),count=count,hits=hits)))
Path('P459.json').write_text(json.dumps(dict(done=True,unique=len(seen),count=count,hits=hits)))




