from pathlib import Path
exec(Path("P1071.py").read_text(encoding="utf-8-sig").split("r={}")[0])
body=D["P20_BodyPose"]
new=[];fixed=[];mov=[];report={}
def add(b,n,par=body,col=(.08,.13,.16,1)):
 o=make(b,'A82_'+n,par,col);new.append(o)
 if par==body:fixed.append(o)
 else:mov.append(o)
 return o
for o in list(s.objects):
 if o.name.startswith("HW_11"):s.collection.objects.unlink(o)
orange=(.86,.33,.06,1);aqua=(.03,.48,.48,1);silver=(.55,.58,.6,1)
zones=rd('../../../电气设计/牛牛/试排82')
for j,z in enumerate(zones[1:]):
 o=add(box(z[:3],z[3:]),('Slack' if j<8 else 'JR')+str(j%8),body,aqua if j<8 else orange)
 o['scope']='space only'
for i,(x,y,z) in enumerate(hp):
 h=D['P20_Hip_'+str(i)]
 for k,b in enumerate(servo(i)):add(b,'Hip%d_%d'%(i,k))
 for sign in [-1,1]:
  xx,yy=slot(i,sign)
  add(cyl((xx,yy,55.98),1.85,1.1),'Cap%d_%d'%(i,sign),body,silver)
  add(cyl((xx,yy,52.43),1,6),'Bolt%d_%d'%(i,sign),body,silver)
  add(cyl((xx,yy,44),2.25,17.6),'Post%d_%d'%(i,sign),body,aqua)
 a=math.radians([218,295,270,270][i])
 for k,b in enumerate(arm(i,a)):add(b,'Drive%d_%d'%(i,k),h,silver)
 add(cyl((x,y,68.55),1.85,1.1),'Center%d'%i,h,silver)
 if i<2:add(box((x+9.6*math.cos(a),y+9.6*math.sin(a),68.97),(9.6,5.6,1.94),a),'Bridge%d'%i,h)
 for l in (10,13):
  add(cyl((x+l*math.cos(a),y+l*math.sin(a),70.55),1.4,.94),'Tie%d_%d'%(i,l),h,silver)
bpy.context.view_layer.update()
for o in new:
 t=tree(o)
 for n,r in ts.items():
  if t.overlap(r):report.setdefault(o.name,[]).append(n)
 for u in new[:new.index(o)]:
  if tree(u).overlap(t):report.setdefault(o.name,[]).append(u.name)
put("P1073",report)
