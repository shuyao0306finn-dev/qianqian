from pathlib import Path
import json,bpy,bmesh,math,numpy as np
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;s.frame_set(1);D=bpy.data.objects
def rd(n):return json.loads(Path(n+'.json').read_text(encoding='utf8'))
def put(n,x):Path(n+'.json').write_text(json.dumps(x,ensure_ascii=False,indent=1),encoding='utf8')
hp=np.array([a['hip_mm']for a in rd('P1061')['axes']])
def tree(o):
 b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world);t=BVHTree.FromBMesh(b);b.free();return t
def box(p,size,ang=0):
 b=bmesh.new();bmesh.ops.create_cube(b,size=1,matrix=Matrix.Translation(Vector(p))@Matrix.Rotation(ang,4,'Z')@Matrix.Diagonal(Vector((*size,1))))
 return b
def cyl(p,r,h,n=(0,0,1)):
 b=bmesh.new();bmesh.ops.create_cone(b,cap_ends=True,segments=56,radius1=r,radius2=r,depth=h,matrix=Matrix.Translation(Vector(p))@Vector(n).to_track_quat('Z','Y').to_matrix().to_4x4());return b
def make(b,name,parent=None,color=(.12,.17,.20,1)):
 m=bpy.data.meshes.new(name);b.to_mesh(m);b.free()
 o=bpy.data.objects.new(name,m);s.collection.objects.link(o);o.parent=parent
 if parent:o.matrix_parent_inverse=parent.matrix_world.inverted()
 mat=bpy.data.materials.new(name);mat.diffuse_color=color;o.data.materials.append(mat);o.color=color
 return o
def servo(i,ang=0,offset=5.6,z=35.5):
 x,y,_=hp[i];cx=x-offset*math.sin(ang);cy=y+offset*math.cos(ang)
 return [box((cx,cy,z+12.11),(12.27,22.72,24.22),ang),box((cx,cy,z+18.615),(12.27,32.39,2.63),ang),cyl((x,y,z+26.06),5.75,3.68),cyl((x,y,z+29.825),2.5,3.85)]
obs=[o for o in s.objects if o.type=='MESH' and not o.name.startswith(('Studio','Visual','HW_11'))]
ts={o.name:tree(o)for o in obs}
def hits(b):
 t=BVHTree.FromBMesh(b)
 return [k for k,v in ts.items()if t.overlap(v)]
def arm(i,ang):
 x,y,z=hp[i];u=(math.cos(ang),math.sin(ang),0)
 return [cyl((x,y,65.395),4.2,5.15),box((x+u[0]*9.665,y+u[1]*9.665,66.445),(15.33,5.1,3.10),ang)]
def slot(i,sign):
 x,y,z=hp[i];return x,y+5.6+sign*13.95
r={}
for i in range(4):
 t={}
 for sign in [-1,1]:
  x,y=slot(i,sign)
  t[sign]=[hits(cyl((x,y,70.5),2.1,29)),hits(cyl((x,y,54),1.9,6)),hits(cyl((x,y,44),2.35,17)),[round(q.z,2)if q else None for q in [ts['P300_Joined'].ray_cast((x+dx,y,52.6),(0,0,-1),32)[0]for dx in (-3,0,3)]]]
 best=[]
 for a in range(0,360,5):
  x,y,z=hp[i]
  aa=math.radians(a)
  p=arm(i,aa)
  h=[hits(b)for b in p]
  for b in p:b.free()
  if not any(h):best.append(a)
  elif a==0:t["h0"]=h
 r[i]=dict(posts=t,horn=best)
put("P1071",r)


