from pathlib import Path
exec(Path('P1071.py').read_text(encoding='utf-8-sig').split('r={}')[0])
r={}
for i,(x,y,z)in enumerate(hp):
 for sign in [-1,1]:
  a,b=slot(i,sign)
  r[f'ear{i}_{sign}']=hits(cyl((a,b,85),2.002,56.8))
 r[f'center{i}']=hits(cyl((x,y,94.2),2.002,50))
exec(Path('P963.py').read_text(encoding='utf-8-sig').split("def pts")[1].split("from mathutils import Matrix")[0].join(["def pts",""]))
for i in range(4):
 h,sf,c,R=axes(i);n=Vector(R[:,2])
 r[f'knee{i}']=hits(cyl(Vector(c)+n*39.13,2.002,75,n))
put('P1134',r)
