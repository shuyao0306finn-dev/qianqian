from pathlib import Path
exec(Path('P901.py').read_text(encoding='utf-8-sig').split('upper=pick')[0].replace('P901.json','P924.json'))
def drop(*p):removed.update(pick(*p))
def probe(name):
 for o in pick('F71_'+name):
  if 'Head' not in o.name:continue
  x,y=[sum(t)/2 for t in bb[o][:2]];z=bb[o][2][1]
  h={}
  for a in obs:
   if a in removed or a==o:continue
   for r in [0,.5,1,1.5,1.75,2]:
    for j in range(32):
     u=math.pi*j/16
     d=base[a].ray_cast(Vector((x+r*math.cos(u),y+r*math.sin(u),z+.001)),Vector((0,0,1)),65)[3]
     if d!=None:h[a.name]=min(h.get(a.name,[10,100]),[r,round(d,3)])
  out['tool'+o.name]=h
drop('S71','E08','E09','E17','E18')
for n in ['Fuse','S2','S3']:probe(n)
drop('C71_Fuse','F71_Fuse','E10','E11','C71_S2','C71_S3','F71_S2','F71_S3','E03','E04','E05','E06','P278')
drop('F71_Battery','C71_Battery')
t=pick('P279','E12','E13','C71_T','F71_T')
for dz in (10,14,17):
 for dx,dy in [(5,0),(8,0),(0,-6),(0,-12),(6,-8)]:
  n=str((dz,dx,dy))
  move(n,t,(dx,dy,0),.25,(0,0,dz))
  if out[n]:continue
  blocks=set()
  for x0 in [-45.5,-41.6]:
   for j in range(32):
    for r in [0,.5,1,1.5,1.75,2]:
     p=Vector((x0+dx+r*math.cos(j*math.pi/16),13+dy+r*math.sin(j*math.pi/16),50.901+dz))
     for a in obs:
      if a not in removed and a not in t and base[a].ray_cast(p,Vector((0,0,1)),65)[0]!=None:blocks.add(a.name)
  out[n]=sorted(blocks)
drop('P275','C71_DFR','F71_DFR')
move('motorNoWire',pick('E16_DFR0753_motor'),(0,0,45),.2)
drop('E16_DFR0753_motor')
l=pick('E16_DFR0753_logic')
for z in [4,7,10,13,16]:
 for y in [1,2,3,4,5,-1,-2,-3]:
  n='b'+str((z,y))
  move(n,l,(0,0,z),.1)
  if not out[n]:move(n,l,(0,y,0),.1,(0,0,z))
  if not out[n]:move(n,l,(0,0,55-z),.2,(0,y,z))
Path('P924.json').write_text(json.dumps(out))
