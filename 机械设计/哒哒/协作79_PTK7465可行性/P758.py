from pathlib import Path
exec(Path('P530.py').read_text(encoding='utf-8-sig').split("out={}")[0])
from mathutils import Vector
o=bpy.data.objects['P340_Arc'];b=bmesh.new();b.from_mesh(o.data);old=measure(b);b.free()
v=[];faces=[];N=32;M=24
for i in range(M+1):
 u=i/M;y=-19.31-21.1*u;x=-69.39+.169*(y+19.35)
 top=49.2-.103*(y+20)+.79
 bot=38.1+10.5*u**.84
 for j in range(N):
  a=j*math.tau/N
  v.append((x+(1.68-.18*u)*math.cos(a),y,(top+bot)/2+(top-bot)/2*math.sin(a)))
  if i:
   h=(i-1)*N+j;l=(i-1)*N+(j+1)%N;faces.append([h,l,l+N,h+N])
faces+=[list(reversed(range(N))),list(range(M*N,(M+1)*N))]
m=bpy.data.meshes.new('P758_web');m.from_pydata(v,[],faces);m.update()
b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));bmesh.ops.triangulate(b,faces=list(b.faces));b.to_mesh(m);b.free()
q=bpy.data.objects.new('P758_Rib',m);s.collection.objects.link(q)
bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=o;o.select_set(True)
mod=o.modifiers.new('P758_web','BOOLEAN');mod.operation='UNION';mod.solver='EXACT';mod.object=q
bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(q,do_unlink=True)
b=bmesh.new();b.from_mesh(o.data);local=measure(b);b.transform(o.matrix_world);world=measure(b)
remain=set(b.verts);islands=[]
while remain:
 todo=[remain.pop()];size=0
 while todo:
  w=todo.pop();size+=1
  for e in w.link_edges:
   a=e.other_vert(w)
   if a in remain:remain.remove(a);todo.append(a)
 islands.append(size)
Path('P758.json').write_text(json.dumps(dict(old=old,local=local,world=world,islands=islands)))
o.data.calc_loop_triangles()
Path('P758mesh.json').write_text(json.dumps(dict(vertices=[list(o.matrix_world@v.co)for v in o.data.vertices],faces=[list(t.vertices)for t in o.data.loop_triangles])))
bpy.ops.wm.save_as_mainfile(filepath=bpy.path.abspath('//P758_前臂内侧渐变加强筋.blend'),compress=True)
exec(Path('P755.py').read_text(encoding='utf-8-sig').replace('(0,1):','(1,):').replace('P755_','P758_'))
