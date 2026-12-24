from pathlib import Path
exec(Path('P1263.py').read_text(encoding='utf-8-sig').split('zones=')[0].replace('>65','>39'))
for k,t,l,u in objs:
 if k.startswith(('E','P12','P0','G0','A82_JR','P278','S71')):print(k,l.round(1),u.round(1))
 if k.startswith('S71'):
  for y in [-14,-10,-6,-2,1]:
   print('ceiling',y,[round(t.ray_cast(Vector((x,y,81)),Vector((0,0,1)))[3] or 0,3)for x in [-19,-15,-10,0,10,15,20,23]])
