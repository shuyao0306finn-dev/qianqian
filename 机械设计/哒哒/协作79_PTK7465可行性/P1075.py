from pathlib import Path
exec(Path("P1071.py").read_text(encoding="utf-8-sig").split("r={}")[0].replace("26.06","25.64").replace("3.68","2.84").replace("29.825","29.405").replace("3.85","4.69"))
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
zones=[[0],[-33.5,-30,57.5,17,6,35],[33.5,-30,58.5,17,6,35],[-28.5,34,65.5,35,6,17],[37,22.5,65.5,6,35,17],[-20.5,-14.5,79,35,17,6],[33.5,-10.5,74,35,17,6],[-20.5,6,74.5,35,6,17],[24.5,16.5,71,17,35,6],[-33.5,-37,57,23,6,10],[33,-37,58.5,10,6,23],[-28.5,41,65,23,6,10],[46,36.5,65,10,23,6],[-19,-28,70.5,10,6,23],[28,-5.5,81,10,23,6],[-20.5,15,78,23,10,6],[23.5,16,78,23,10,6]]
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
  rear=i>1 and sign>0
  add(cyl((xx,yy,50.45 if rear else 44),2.05,4.7 if rear else 17.6),'Post%d_%d'%(i,sign),body,aqua)
 a=math.radians([228,162,270,270][i])
 for k,b in enumerate(arm(i,a)):add(b,'Drive%d_%d'%(i,k),h,silver)
 add(cyl((x,y,68.55),1.85,1.1),'Center%d'%i,h,silver)
 if i<2:add(box((x+9.6*math.cos(a),y+9.6*math.sin(a),68.97),(9.6,5.6,1.94),a),'Bridge%d'%i,h)
 for l in (10,13):
  add(cyl((x+l*math.cos(a),y+l*math.sin(a),70.55 if i<2 else 70.71),1.4,.94),'Tie%d_%d'%(i,l),h,silver)
bpy.context.view_layer.update()
for o in new:
 t=tree(o)
 for n,r in ts.items():
  if t.overlap(r):report.setdefault(o.name,[]).append(n)
 for u in new[:new.index(o)]:
  if tree(u).overlap(t):report.setdefault(o.name,[]).append(u.name)
put("P1074",report)
other={o.name:tree(o)for o in fixed+obs if o.parent==body or o.parent==None}

res={}
for i in range(4):
 for a in np.arange(-16 if i<2 else -6,16.1 if i<2 else 6.1,.5):
  v=Vector(hp[i]);m=Matrix.Translation(v)@Matrix.Rotation(math.radians(a),4,'Z')@Matrix.Translation(-v)
  for o in mov:
   if o.parent!=D['P20_Hip_'+str(i)]:continue
   b=bmesh.new();b.from_mesh(o.data);b.transform(m);t=BVHTree.FromBMesh(b);b.free()
   for n,q in other.items():
    if t.overlap(q):res.setdefault(o.name+'/'+n,[]).append(float(a))
put("scan82",{k:[min(v),max(v)]for k,v in res.items()})
