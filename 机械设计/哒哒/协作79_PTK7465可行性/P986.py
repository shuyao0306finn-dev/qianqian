from pathlib import Path
exec(Path('P915.py').read_text(encoding='utf-8-sig').split("move('motor'")[0].replace('P915','P986'))
m=pick('E16_DFR0753_motor','P275')
e=pick('E15')[0]
def transmove(objects,trans):
 for o in objects:
  b=bmesh.new();b.from_mesh(o.data);b.transform(trans@o.matrix_world)
  bounds=[(min(a),max(a))for a in zip(*[trans@o.matrix_world@Vector(v)for v in o.bound_box])]
  t=None
  for j in obs:
   if j in objects or j in removed:continue
   if any(min(v[1],w[1])<=max(v[0],w[0])+.00005 for v,w in zip(bounds,bb[j])):continue
   if t is None:t=BVHTree.FromBMesh(b)
   if t.overlap(base[j]):b.free();return [o.name,j.name]
  b.free()
import numpy as np
wire=json.loads(Path('P980wire.json').read_text())
def traj(a,b,L=7.95):
 c=Vector((0,-18.44122,52.45));t=np.linspace(0,1,65)
 w=np.radians(a)*t+b*np.sin(t*np.pi)
 wm=(w[:-1]+w[1:])*.5
 y=np.r_[0,np.cumsum(np.cos(wm))*L/64];z=np.r_[0,np.cumsum(np.sin(wm))*L/64]
 d=Vector((0,y[-1],z[-1]))
 q=Matrix.Translation(c+d)@Matrix.Rotation(math.radians(a),4,'X')@Matrix.Translation(-c-Vector((0,L,0)))
 return q,y,z,w

mot=pick('E16_DFR0753_motor')[0];lines=pick('P275');block=pick('E16_DFR0753_logic')[0]
verts={o:np.array([list(o.matrix_world@v.co)for v in o.data.vertices]) for o in m}
orig={o:o.matrix_world.copy()for o in obs}
polys={mot:[list(f.vertices)for f in mot.data.polygons]}
for o in lines:
 N=len(verts[o])//32+64
 polys[o]=[[32*i+j,32*i+(j+1)%32,32*i+32+(j+1)%32,32*i+32+j]for i in range(N-1) for j in range(32)]+[list(reversed(range(32))),list(range((N-1)*32,N*32))]
def flex(a):
 b=.395*min(a/3,1,max(0,(20-a)/13))
 q,y,z,w=traj(a,b)
 u=np.array(q);f=lambda p:p@u[:3,:3].T+u[:3,3]
 vs={mot:f(verts[mot])}
 for o in lines:
  p=verts[o].reshape(-1,32,3)
  center=np.array(wire[o.name]['centerline'][15])
  d=p[15]-center
  x0=np.tile(d[:,0],(64,1))
  y0=np.cos(w[1:,None])*d[:,1]-np.sin(w[1:,None])*d[:,2]+y[1:,None]
  z0=np.sin(w[1:,None])*d[:,1]+np.cos(w[1:,None])*d[:,2]+z[1:,None]
  r=center+np.stack([x0,y0,z0],axis=2)
  vs[o]=np.concatenate([p[:16],r,f(p[16:])]).reshape(-1,3)
 return vs,q,b
def apply(vs):
 for o,p in vs.items():
  base[o]=BVHTree.FromPolygons(p.tolist(),polys[o])
  bb[o]=list(zip(p.min(0),p.max(0)))
def check():
 hits=[]
 for a in m:
  for o in obs:
   if o in removed or o==a or not close(a,o):continue
   if base[a].overlap(base[o]):hits.append([a.name,o.name])
 return hits
def behind():
 probe("DFR_logic")
 drop("F71_DFR_logic")
 move("capLogic",pick("C71_DFR_logic"),(0,0,60),.1)
 drop("C71_DFR_logic")
 move("logic1",[block],(0,0,10),.1)
 move("logic2",[block],(0,2,0),.1,(0,0,10))
 move("logic3",[block],(0,0,90),.2,(0,2,10))
r={};peak=0.;length={o.name:[]for o in lines}
for a in np.round(np.r_[np.arange(0,8,.1),np.arange(8,70.01,.5)],3):
 vs,q,b=flex(a);apply(vs);hit=check()
 peak=max(peak,(math.radians(a)+math.pi*b)/7.95)
 for o in lines:
  p=vs[o].reshape(-1,32,3).mean(1)
  length[o.name].append(float(np.linalg.norm(np.diff(p,axis=0),axis=1).sum()))
 if hit:r[str(a)]=hit
behind()
print('hit',len(r),list(r.items())[:2],list(r.items())[-1:])
print('radius',1/peak,'length',[(min(l),max(l))for l in length.values()])
print('lower',[(k,v)for k,v in out.items() if v])
Path('P986result.json').write_text(json.dumps(dict(sweep=r,length=length,radius=1/peak,service=out)))
