from pathlib import Path
exec(Path('P1202.py').read_text(encoding='utf-8-sig').split('q=np.vstack')[0])
for i,t in [(2,-5.75),(3,-6.2)]:
 h=hs[i];h.rotation_quaternion=qs[i]@Quaternion((0,0,1),math.radians(t));bpy.context.view_layer.update()
 o=D['P289_'+str(i+3)];a=tree(o)
 for b in fixed:
  v=a.overlap(cache[b])
  if not v:continue
  pts=[]
  for k,l in v:
   for e in o.data.polygons[k].edge_keys:
    u,w=[o.matrix_world@o.data.vertices[j].co for j in e];p=cache[b].ray_cast(u,w-u,(w-u).length)[0]
    if p:pts.append(tuple(o.matrix_world.inverted()@p))
  if pts:
   pp=np.array([list(Matrix.Translation(hp)@p) for p in []]) if False else np.array(pts)
   print(i,b.name,len(v),pp.min(0),pp.max(0))
 print(o.matrix_world)
