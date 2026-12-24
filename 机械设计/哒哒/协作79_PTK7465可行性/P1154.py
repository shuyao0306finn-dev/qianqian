from pathlib import Path
exec(Path('P1071.py').read_text(encoding='utf-8-sig').split('r={}')[0])
for i in [2,3]:
 x,y,z=hp[i];sig=np.sign(x)
 for a in range(-90,91,10):
  rot=Matrix.Translation((x,y,0))@Matrix.Rotation(math.radians(a*sig),4,'Z')@Matrix.Translation((-x,-y,0))
  p=[];bad=set()
  for o in obs:
   if not o.name.startswith((f'A82_Drive{i}_1',f'A82_Tie{i}_')):continue
   b=bmesh.new();b.from_mesh(o.data);b.transform(rot@o.matrix_world)
   bad.update(k for k in hits(b) if o.parent!=D[k].parent)
   if BVHTree.FromBMesh(b).overlap(BVHTree.FromBMesh(cyl((*slot(i,-1),85),2.002,56.8))):bad.add('tool')
   b.free()
   if 'Tie' in o.name:
    q=rot@Vector((x,y-int(o.name.split('_')[-1]),75));w=ts['P289_'+str(i+3)].ray_cast(q,(0,0,-1),9)[0];p.append(round(w.z,2) if w else None)
  if not bad or i==2:print(i,a,bad,p)
