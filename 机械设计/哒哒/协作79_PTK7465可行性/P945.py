from pathlib import Path
def run(n,m):
 t=Path('P%d.py'%n).read_text(encoding='utf-8-sig').replace('P%d.json'%n,'P%d.json'%m).replace('P895all.json','P945all.json')
 exec(t,dict(__file__=__file__))
run(898,946)
run(901,947)
run(895,945)
run(915,948)
from pathlib import Path
exec(Path("P899.py").read_text(encoding="utf-8-sig").replace('P899','P949'))
diag={}
for x,y,z,part in [(-23,.35,75.3,'P278_ServiceTray'),(0,20.8,53,'P300_Joined')]:
 t=ts[D[part]];dr=[]
 for i in range(1,23):
  for j in range(96):
   a=(j+.37)*math.pi/48
   dr.append(t.ray_cast(Vector((x,y,z-i*.1)),Vector((math.cos(a),math.sin(a),0)),4)[3])
 diag[part]=[min(dr),max(dr),t.ray_cast(Vector((x,y,z+.1)),Vector((0,0,-1)))[0].z]
diag['logic']=[cast(0,y)for y in [42,43,44,45,46]]
diag['sweep']={}
for o in obs:
 if not o.name.startswith(('E03','E05')):continue
 pos=o.matrix_world.copy();m=o.modifiers.new('Overlap','BOOLEAN');m.operation='INTERSECT';m.solver='EXACT';m.object=D['P278_ServiceTray']
 for i in range(6):
  o.matrix_world=pos.copy();o.matrix_world.translation.x-=.15*i;bpy.context.view_layer.update()
  b=bmesh.new();b.from_mesh(o.evaluated_get(dg).data);b.transform(o.matrix_world)
  diag['sweep'][o.name+str(i)]=[len(b.faces),b.calc_volume() if b.faces else 0];b.free()
 o.modifiers.remove(m);o.matrix_world=pos;bpy.context.view_layer.update()
Path('P949diag.json').write_text(json.dumps(diag))
exec(Path('P896.py').read_text(encoding='utf-8-sig').replace('P893.json','P945all.json').replace('P896.json','P949vol.json'))
