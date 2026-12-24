from pathlib import Path
exec(Path("P1071.py").read_text(encoding='utf-8-sig').split("r={}")[0])
r={}
for i in range(4):
 x,y,z=hp[i]
 for sign in (-1,1):
  xx,yy=slot(i,sign)
  r[f'{i}_{sign}']=[n for n in hits(cyl((xx,yy,85),2.002,56.8))if not n.startswith('S71') and D[n].parent==D['P20_BodyPose']]
 for t in [0.5,1,2,4,6,8,10,12,16,20,24,28,32,36,40,48]:
  bad=set()
  for b in servo(i,z=35.5+t):
   bad.update(n for n in hits(b) if not n.startswith(('S71','A82_Bolt','A82_Cap','A82_Hip'+str(i),'A82_Slack','A82_JR','A82_Aux'))and D[n].parent==D['P20_BodyPose'])
  if bad:r[f'lift{i}_{t}']=list(bad)
put('P1135',r)
