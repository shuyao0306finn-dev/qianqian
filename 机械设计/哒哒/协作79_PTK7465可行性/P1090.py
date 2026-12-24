from pathlib import Path
exec(Path('P1071.py').read_text(encoding='utf-8-sig').split('r={}')[0])
r={}
for i in range(4):
 for sign in (-1,1):
  x,y=slot(i,sign);a=[]
  for dx in np.arange(-7,7.1,.5):
   xx=x+dx*np.sign(x)
   p=ts["P300_Joined"].ray_cast((xx,y,51),(0,0,-1),30)[0]
   if not p:continue
   h=hits(cyl((xx,y,(p.z+51)/2),1.45,51-p.z+.4))+hits(box(((x+xx)/2,y,50.25),(abs(dx)+2.9,3,3)))
   bad=set(k for k in h if not k.startswith(('P300','A82_Bolt','A82_Post')))
   if not bad:a.append([dx,round(p.z,2)])
  r[str((i,sign))]=a
put('P1090',r)
