from pathlib import Path
exec(Path('P1147.py').read_text(encoding='utf-8-sig').split("base=D")[0])
from mathutils import Quaternion
r={}
for i,t in [(2,-5.95),(3,-6.35)]:
 o=D['P289_'+str(i+3)];h=o.parent;q=Quaternion(rd('P1112')[h.name]);h.animation_data_clear();h.rotation_quaternion=q@Quaternion((0,0,1),math.radians(t));bpy.context.view_layer.update()
 for n in (['E02_battery_2S']if i==2 else ['S71_UpperShell_InternalSeat_CandidateA','P300_Joined']):
  w=D[n];b=bmesh.new();b.from_mesh(w.data);b.transform(w.matrix_world)
  union(o,b,'DIFFERENCE')
 h.rotation_quaternion=q;bpy.context.view_layer.update();r[i]=assess(o);print(i,r[i][0],len(r[i][1]))
put('P1205',r)
lib=bpy.data.libraries.write(str(Path.cwd()/'P1205_trial.blend'),{D['P289_5'].data,D['P289_6'].data},compress=True)
