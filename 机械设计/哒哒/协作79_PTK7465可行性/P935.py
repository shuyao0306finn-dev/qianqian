from pathlib import Path
exec(Path('P893.py').read_text(encoding='utf-8-sig').split('auditdata={}')[0])
for o in obs:
 if 'HornPlan' in o.name or 'SHAFT' in o.name or 'DFR_motor_Rear' in o.name or 'Hip_FR' in o.name:
  print(o.name,group(o),list(o.keys()),[list(x)for x in o.matrix_world])
  print([[round(x,3)for x in o.matrix_world@v.co]for v in o.data.vertices][:10])
  if 'Horn' in o.name:print('P',list(o.parent.matrix_world.translation),[[round(x,3)for x in o.matrix_world@v.co]for v in list(o.data.vertices)[-5:]])
for o in obs:
 if 'Hip_' in o.name:
  b=geo(D['S71_UpperShell_InternalSeat_CandidateA']);print(o.name,sorted([(round(t[3],4),list(p),list(t[0])) for v in o.data.vertices if (t:=b.find_nearest(p:=o.matrix_world@v.co))])[:1])
