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
zones=rd('../../../动作研究/迈迈/协作82/试排冻结')
zones[1][0]+=1.65
put('P1081zones',zones)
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
put("P1081",report)
def relieve(mm):
 for i in [2,3]:
  o=D["P316_Rear_"+str(i)]
  m=o.matrix_world.copy();iv=m.inverted()
  for v in o.data.vertices:
   p=m@v.co
   x=abs(p.x)
   def sm(z):z=min(1,max(0,z));return z*z*(3-2*z)
   p.x+=(-1 if i==2 else 1)*(-mm)*sm((x-57.8)/3.5)*sm((70-x)/7)*sm((p.y-34)/8)*sm((p.z-19)/10)
   if abs(p.x)!=x:v.co+=iv.to_3x3()@Vector((p.x-(1 if i==3 else -1)*x,0,0))
  o.data.update()

relieve(1.15)
exec(Path('P530.py').read_text(encoding='utf-8-sig').split('out={}')[0])
r={}
for o in [D['P316_Rear_2'],D['P316_Rear_3']]+[p for p in new if 'Post' in p.name or 'Bridge' in p.name]:
 b=bmesh.new();b.from_mesh(o.data);b.transform(o.matrix_world);r[o.name]=measure(b);b.free()
put("P1086mesh",r)
X=np.load('../../../动作研究/迈迈/协作82/lean_1047_1.npz')['X']
from mathutils import Quaternion
hs=[D['P20_Hip_'+str(i)]for i in range(4)];ks=[D[('P20_Knee_'if i<2 else 'P59_Knee_')+str(i)]for i in range(4)]
frames=np.array(rd('P1050time')['frames'])
src=Path('P1050.py').read_text(encoding='utf-8-sig')
exec(src[src.index('for j,o in enumerate'):src.index('old=np')])
s.name='P1086 | 1047-1 倾身干涉复核'
s['scope']='0.5 degree lean, adjusted rear collar. Hardware and wire volumes are fit studies. No print.'
s.frame_set(1)
for a in s.timeline_markers:a.name="参考 "+a.name
s.timeline_markers.new("后足3原碰撞",frame=round(frames[241]))
s.timeline_markers.new("原最小支撑余量",frame=round(frames[281]))
bpy.ops.wm.save_as_mainfile(filepath=str(Path.cwd()/'P1086_四髋与后足让位复核.blend'),compress=True)
