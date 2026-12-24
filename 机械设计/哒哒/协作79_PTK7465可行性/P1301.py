from pathlib import Path
exec(Path('P1300.py').read_text(encoding='utf-8-sig').split('for t in [[')[0])
for k,t,l,u in objs:
 if k.startswith('C71_S2'):
  for y in [-14,-12,-10,-9,-8]:
   print(y,[str(t.ray_cast(Vector((x,y,76)),Vector((0,0,-1)))[0]) for x in [7,9,11,12]])
for t in [[-9,.2,74,4,3,3],[14,.2,74,4,3,3],[14,-7,81,3,19,9],[-9,-7,81,3,19,9],[2,-7,76.6,30,16.6,1.8],[8,-6,72,4.2,4.2,13]]:
 print(t,hit(t[:3],t[3:]))
