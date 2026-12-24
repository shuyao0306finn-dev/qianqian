from pathlib import Path
root=Path.cwd();folder=root/'机械设计/哒哒/协作72_真实线束与后腿'
base=(root/'机械设计/哒哒/协作71_局部接口与固定/复核71_过程15.py').read_text(encoding='utf8').split('from itertools import combinations, product')[0]
exec(compile(base,'own_geometry_helpers','exec'))
folder=root/'机械设计/哒哒/协作72_真实线束与后腿'
import numpy as np, heapq, itertools, time
scene=bpy.context.scene;scene.frame_set(1)
radius=1.45;clearance=.75;limit=radius+clearance;step=2.0
fixed=[o for o in objects if o.type=='MESH' and not o.hide_get() and not o.hide_render and o.name!='StudioFloor' and not o.name.startswith(('WIRE72','Visual','AUDIT72','ENV72','HW_01b'))]
obs=[]
for o in fixed:
 bm=world_bmesh(o);tree=BVHTree.FromBMesh(bm);bm.free();lo,hi=bounds(o);obs.append((o.name,np.array(lo),np.array(hi),tree))
# Convex hull restricts planning to body volume; actual solid surfaces remain obstacles.
bm=bmesh.new()
for n in ['01_LowerBelly_Black','S71_UpperShell_InternalSeat_CandidateA']:
 for p in coords(objects[n]):bm.verts.new(p)
bmesh.ops.convex_hull(bm,input=list(bm.verts),use_existing_faces=False)
center=average([v.co for v in bm.verts]);planes=[];offset=[]
for f in bm.faces:
 n=f.normal.copy();c=f.calc_center_median()
 if n.dot(c-center)<0:n=-n
 planes.append(tuple(n));offset.append(n.dot(c))
N=np.array(planes);D=np.array(offset);bm.free()
ray=Vector((.731,.493,.471)).normalized()
def inside(tree,p):
 hitcount=0;orig=Vector(p)
 for i in range(80):
  h=tree.ray_cast(orig,ray,1000)
  if h[0] is None:return hitcount%2==1
  hitcount+=1;orig=h[0]+ray*.0005
 return True
rawcache={}
def free_raw(t):
 k=tuple(round(float(v),3)for v in t)
 if k in rawcache:return rawcache[k]
 p=np.array(t)
 if np.min(D-N@p)<limit:rawcache[k]=False;return False
 for name,lo,hi,tree in obs:
  if np.any(p<lo-limit)or np.any(p>hi+limit):continue
  h=tree.find_nearest(Vector(p),limit)
  if h[3] is not None:rawcache[k]=False;return False
  if np.all(p>=lo)and np.all(p<=hi)and inside(tree,p):rawcache[k]=False;return False
 rawcache[k]=True;return True
def point(k):return np.array(k,dtype=float)*step
def nearest_free(p):
 k=tuple(int(round(v/step))for v in p);candidates=[]
 for dx,dy,dz in itertools.product(range(-3,4),repeat=3):
  q=(k[0]+dx,k[1]+dy,k[2]+dz);d=float(np.linalg.norm(point(q)-p));candidates.append((d,q))
 for d,q in sorted(candidates):
  if free_raw(point(q)):return q,d
 return None,None
neighbors=[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]
def los(a,b):
 delta=np.array(b)-a;L=np.linalg.norm(delta)
 for t in np.linspace(0,1,max(2,int(math.ceil(L/.7))+1)):
  if not free_raw(np.array(a)+t*delta):return False
 return True
def plan(start,end):
 s,sd=nearest_free(np.array(start));e,ed=nearest_free(np.array(end))
 if s is None or e is None:return {'error':'no free regional endpoint','start':s,'end':e}
 q=[(0,0,s)];dist={s:0};parents={};t0=time.time();visited=0
 while q:
  f,g,u=heapq.heappop(q)
  if g!=dist.get(u):continue
  visited+=1
  if u==e:break
  if visited>65000 or time.time()-t0>75:return {'error':'search limit, not proof of no capacity','visited':visited}
  up=point(u)
  for a in neighbors:
   v=tuple(u[i]+a[i]for i in range(3));nd=g+step
   if nd>=dist.get(v,1e20):continue
   vp=point(v)
   if not free_raw(vp)or not free_raw((up+vp)/2):continue
   dist[v]=nd;parents[v]=u;heur=float(np.linalg.norm((np.array(v)-e)*step));heapq.heappush(q,(nd+heur,nd,v))
 else:return {'error':'no path in this grid/obstacle budget, not global capacity proof','visited':visited}
 path=[e]
 while path[-1]!=s:path.append(parents[path[-1]])
 path=[point(k).tolist()for k in path[::-1]]
 simplified=[path[0]];i=0
 while i<len(path)-1:
  j=len(path)-1
  while j>i+1 and not los(np.array(path[i]),np.array(path[j])):j-=1
  simplified.append(path[j]);i=j
 return {'points':simplified,'regional_start_offset_mm':sd,'regional_end_offset_mm':ed,'visited':visited,'length_before_bend_mm':sum(math.dist(a,b)for a,b in zip(simplified,simplified[1:]))}
inputs=[('P02',[-5,29,60.55],[-34,-9,66]),('P03',[-34,-9,66],[-36,24,44]),('P04',[-34,-9,66],[36,24,44]),('G01',[-40,-9,66],[-39,30,45]),('G02',[-40,-9,66],[39,30,45]),('M01',[-33,32,45],[-44,-18,72]),('M02',[-39,32,45],[-48,-18,76])]
res=[]
for name,start,end in inputs:
 r=plan(start,end);r.update(id=name,requested_regional_start=start,requested_regional_end=end);res.append(r);print('PLAN',name,r,flush=True)
out={'model_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'scope':'Rigid free-space candidate planning for seven source-backed OD2.9 branches, 0.75mm guide clearance and2mm grid. Actual pins unregistered. No wire-wire, bend/motion or terminal closure acceptance. Convex body hull is guide volume only; any subsequent rounded tube must be rechecked against actual closed CAD. Search failure is not proof of body too small.','routes':res,'occupancy_queries':len(rawcache)}
(folder/'隐藏主干自由通道试算.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8');print('DONE',flush=True)
