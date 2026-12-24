from pathlib import Path
exec(Path('P893.py').read_text(encoding='utf-8-sig').split('auditdata={}')[0])
import math
def inspect(o,x):
 box0=box(o);axis=1 if 'OLED' in o.name else 2
 z=Vector((0,1,0)if axis==1 else (0,0,1))
 center=Vector([sum(a)/2 for a in box0]);center.x=x
 side=z.cross(Vector((1,0,0)))
 out={}
 for b in obs:
  if b==o or '_Head' in b.name or 'Shank' in b.name:continue
  if any(center[i]<lo-3 or center[i]>hi+3 for i,(lo,hi) in enumerate(bb[b]) if i!=axis):continue
  walls=[]
  for step in [-1.8,-1.2,-.6,0,.6,1.2,1.8]:
   pt=center+z*step;ds=[]
   for j in range(12):
    t=j*math.pi/6
    dist=ts[b].ray_cast(pt,Vector((math.cos(t),0,0))+side*math.sin(t),3)[3]
    if dist!=None:ds.append(round(dist,3))
   if ds:walls.append([step,len(ds),min(ds),max(ds)])
  top=ts[b].ray_cast(center+3.21*z,z,40)[3]
  below=ts[b].ray_cast(center-2.01*z,-z,25)[3]
  if walls or top!=None or below!=None:out[b.name]=[walls,top,below]
 return out
ts={o:geo(o) for o in obs};bb={o:box(o)for o in obs};out={}
for o in obs:
 if 'Shank' not in o.name:continue
 for x in ([-21.5,21.5]if 'Speaker' in o.name else [sum(bb[o][0])/2]):
  out[o.name+'_'+str(round(x,2))]=inspect(o,x)
Path('P898.json').write_text(json.dumps(out))
