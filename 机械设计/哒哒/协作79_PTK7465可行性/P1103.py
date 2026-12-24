from pathlib import Path
exec(Path("P1071.py").read_text(encoding="utf-8-sig").split("r={}")[0])
exec(Path("P1094.py").read_text(encoding="utf-8-sig").split('def union')[1].split('for i in range(4)')[0].join(['def union','']))
exec(Path('P530.py').read_text(encoding='utf-8-sig').split('out={}')[0])
r={}
for i in [2,3]:
 o=D['P289_'+str(i+3)];h=o.parent
 a=hp[i];sig=np.sign(a[0])
 union(o,box((sig*52,35.067,41),(7.66,5.22,7.13)),'DIFFERENCE')
 if i==3:
  src=D['P289_5'];b=bmesh.new();b.from_mesh(src.data)
  b.transform(o.matrix_world.inverted()@Matrix.Diagonal((-1,1,1,1))@src.matrix_world);bmesh.ops.reverse_faces(b,faces=list(b.faces));b.to_mesh(o.data);b.free();o.data.update()
 b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world);w=measure(b)
 left=set(b.verts);parts=[]
 while left:
  st=[left.pop()];cnt=0
  while st:
   u=st.pop();cnt+=1
   for e in u.link_edges:
    v=e.other_vert(u)
    if v in left:left.remove(v);st.append(v)
  parts.append(cnt)
 b.free();q=h.rotation_quaternion.copy();act=h.animation_data.action;h.animation_data.action=None;hit=[]
 for ang in np.arange(-8,8.01,.25):
  from mathutils import Quaternion
  h.rotation_quaternion=q@Quaternion((0,0,1),math.radians(ang));bpy.context.view_layer.update()
  if tree(o).overlap(ts['A82_Hip%d_0'%i]):hit.append(ang)
 h.animation_data.action=act;s.frame_set(1)
 r[i]=[w,parts,hit]
put('P1103',r)
