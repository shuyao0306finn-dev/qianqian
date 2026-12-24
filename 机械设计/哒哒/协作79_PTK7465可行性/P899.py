from pathlib import Path
exec(Path("P898.py").read_text(encoding="utf-8-sig").split('for o in obs:\n if')[0])
from itertools import combinations
out={}
for k in ['P278_ServiceTray','P300_Joined','C71_Fuse_RearKeeper','C71_DFR_motor_RearKeeper','P275_P03','E16_DFR0753_logic','E16_DFR0753_motor','S71_UpperShell_InternalSeat_CandidateA','P279_TGrip']:
 o=bpy.data.objects[k];m=o.data;m.calc_loop_triangles()
 out[k]=dict(vertices=[list(o.matrix_world@v.co)for v in m.vertices],faces=[list(t.vertices) for t in m.loop_triangles])
Path('P899geo.json').write_text(json.dumps(out))
def cast(x,y,z=95.1):
 t={}
 for o in obs:
  if not(bb[o][0][0]<x<bb[o][0][1] and bb[o][1][0]<y<bb[o][1][1]):continue
  a=[];p=Vector((x,y,z))
  for _ in range(24):
   q=ts[o].ray_cast(p,Vector((0,0,-1)))[0]
   if q is None:break
   a.append(round(q.z,3));p=q-Vector((0,0,.0002))
  if a:t[o.name]=a
 return t
points=[(-23,y) for y in [-1.6,-.9,0,.35,1.51,2.25,3.2]]+[(x,y) for x in [.05,-2.5,2.1]for y in [17.9,18.9,19.51,20.81,21.8,22.7,23.6]]
Path('P899.json').write_text(json.dumps({str(p):cast(*p)for p in points}))
def inside(v,b):
 if not all(lo<v[i]<hi for i,(lo,hi) in enumerate(bb[b])):return False
 return all((q:=ts[b].ray_cast(v,Vector(u)))[0]!=None and q[3]>.0001 and q[1].dot(Vector(u))>0 for u in [(1,.23,.19),(-.15,-1,.12),(.11,.18,-1),(-1,-.33,-.22)])
hits={}
for a,b in combinations(obs,2):
 if not close(a,b) or ts[a].overlap(ts[b]):continue
 for u,v in ((a,b),(b,a)):
  for p in list(u.data.vertices)[::max(1,len(u.data.vertices)//64)]:
   if inside(u.matrix_world@p.co,v):
    hits[u.name+' in '+v.name]=list(u.matrix_world@p.co);break
Path('P899inside.json').write_text(json.dumps(hits))
