from pathlib import Path
root=Path.cwd()
base=(root/'机械设计/哒哒/协作71_局部接口与固定/复核71_过程15.py').read_text(encoding='utf8').split('from itertools import combinations, product')[0]
exec(compile(base,'own_boolean_helpers','exec'))
folder=root/'机械设计/哒哒/协作72_真实线束与后腿'
scene=bpy.context.scene;scene.frame_set(1)
wires=[objects['REROUTE72_P03'],objects['REROUTE72_G01']]
fixed=[o for o in objects if o.type=='MESH' and not o.hide_get() and not o.hide_render and o.name!='StudioFloor' and not o.name.startswith(('WIRE72','REROUTE72','Visual','AUDIT72','ENV72','HW_01b'))]
fixed.append(objects['ENV72_XFC506_53_Max_45p5x14p25x20'])
tests=[];bad=[];uncertain=[]
def vol(o):
 bm=world_bmesh(o);v=abs(bm.calc_volume());bm.free();return v
volumes={o.name:vol(o)for o in wires+fixed}
for w in wires:
 a,b=bounds(w)
 for o in fixed:
  c,d=bounds(o)
  if any(min(b[i],d[i])-max(a[i],c[i])<=1e-5 for i in range(3)):continue
  v=intersection(w,o)
  rec={'wire':w.name,'fixed':o.name,'volume_mm3':v};tests.append(rec)
  if v>min(volumes[w.name],volumes[o.name])+.01:uncertain.append(rec)
  elif v>.001:bad.append(rec)
between=intersection(*wires)
# Reuse own exact distance helper without running historical outputs.
s=(root/'机械设计/哒哒/协作70_全件安装续接/复核70_关键距离.py').read_text(encoding='utf8')
exec(compile(s[s.index('import numpy as np'):s.index("folder=root/'机械设计/哒哒/协作70_全件安装续接'")],'own_distance_helper','exec'))
dist=[]
for a,b in [('REROUTE72_P03','REROUTE72_G01'),('REROUTE72_P03','03_Upper_Deck_Tray_Printable'),('REROUTE72_G01','03_Upper_Deck_Tray_Printable'),('REROUTE72_P03','S71_UpperShell_InternalSeat_CandidateA'),('REROUTE72_G01','S71_UpperShell_InternalSeat_CandidateA')]:
 dv,iv=exact_distance(objects[a],objects[b]);dist.append({'a':a,'b':b,'distance_mm':dv,'intersection_mm3':iv});print('DIST',a,b,dv,flush=True)
res={'model_sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),'scope':'Two repaired OD2.9 regional static routes only. All original50 drafts remain failed/history, not fixed by hiding. Actual pins/terminal housings, supplier bend radius, retention, strain relief, wire motion and full harness NOT accepted. Extra OEM maximum fuse-holder envelope included as conservative obstacle.','exact_static_tests':len(tests),'collisions':bad,'boolean_sanity_failures':uncertain,'wire_wire_intersection_mm3':between,'distances':dist,'routes':[json.loads(o['route_data'])for o in wires]}
(folder/'过程20_两段静态核查.json').write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding='utf8');print('RESULT',len(bad),len(uncertain),between,flush=True)
